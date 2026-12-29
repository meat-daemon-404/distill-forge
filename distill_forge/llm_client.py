"""Zero-dependency OpenAI-compatible LLM client with retry, budget tracking, and cache.

Supports:
- Any OpenAI-compatible `/chat/completions` endpoint (OpenAI, DeepSeek, Qwen, vLLM,
  OpenRouter, SenseNova, local Ollama/LMStudio).
- Model fallback chains (`model_a,model_b`) with exponential backoff on 429/5xx.
- Persistent SHA-256 disk response cache so interrupted overnight runs resume cleanly
  without re-paying tokens for completed prompts.
- Token usage accounting and hard budget stop (`max_total_tokens`).
"""

from __future__ import annotations

import hashlib
import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable


class LLMClientError(RuntimeError):
    """Raised when an LLM request fails after exhausting retries and fallbacks."""


class TokenBudgetExceeded(LLMClientError):
    """Raised when cumulative token usage exceeds the configured hard cap."""


@dataclass
class TokenUsage:
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    requests: int = 0
    cache_hits: int = 0

    def add(self, prompt: int, completion: int, total: int | None = None) -> None:
        self.prompt_tokens += max(0, int(prompt))
        self.completion_tokens += max(0, int(completion))
        self.total_tokens += max(0, int(total if total is not None else prompt + completion))
        self.requests += 1

    def to_dict(self) -> dict[str, int]:
        return {
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
            "total_tokens": self.total_tokens,
            "requests": self.requests,
            "cache_hits": self.cache_hits,
        }


@dataclass
class LLMConfig:
    base_url: str = field(
        default_factory=lambda: os.environ.get("DISTILL_BASE_URL")
        or os.environ.get("OPENAI_BASE_URL")
        or "https://api.openai.com/v1"
    )
    api_key: str = field(
        default_factory=lambda: os.environ.get("DISTILL_API_KEY")
        or os.environ.get("OPENAI_API_KEY")
        or ""
    )
    models: tuple[str, ...] = field(
        default_factory=lambda: tuple(
            m.strip()
            for m in (
                os.environ.get("DISTILL_MODEL")
                or os.environ.get("OPENAI_MODEL")
                or "gpt-4o-mini"
            ).split(",")
            if m.strip()
        )
    )
    timeout: int = 120
    max_retries: int = 3
    retry_backoff: float = 2.0
    max_total_tokens: int | None = None
    cache_dir: Path | None = None


class OpenAICompatClient:
    """Resilient OpenAI-compatible chat completion client with optional disk cache."""

    def __init__(
        self,
        config: LLMConfig | None = None,
        transport: Callable[[str, dict[str, str], dict[str, Any], int], dict[str, Any]] | None = None,
    ) -> None:
        self.config = config or LLMConfig()
        self.usage = TokenUsage()
        self._transport = transport or self._urllib_post
        if self.config.cache_dir is not None:
            self.config.cache_dir.mkdir(parents=True, exist_ok=True)

    @property
    def is_configured(self) -> bool:
        return bool(self.config.api_key and self.config.base_url and self.config.models)

    def _cache_key(
        self,
        messages: list[dict[str, str]],
        temperature: float,
        max_tokens: int,
        model: str,
        response_format: dict[str, Any] | None,
    ) -> str:
        payload = json.dumps(
            {
                "model": model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "response_format": response_format,
            },
            sort_keys=True,
            ensure_ascii=False,
        )
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def _read_cache(self, key: str) -> str | None:
        if self.config.cache_dir is None:
            return None
        path = self.config.cache_dir / f"{key}.json"
        if not path.exists():
            return None
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            self.usage.cache_hits += 1
            return str(data["content"])
        except (OSError, KeyError, json.JSONDecodeError):
            return None

    def _write_cache(self, key: str, content: str, model: str) -> None:
        if self.config.cache_dir is None:
            return
        path = self.config.cache_dir / f"{key}.json"
        tmp = self.config.cache_dir / f"{key}.json.tmp"
        tmp.write_text(
            json.dumps({"model": model, "content": content}, ensure_ascii=False),
            encoding="utf-8",
        )
        tmp.replace(path)

    def _urllib_post(
        self,
        url: str,
        headers: dict[str, str],
        payload: dict[str, Any],
        timeout: int,
    ) -> dict[str, Any]:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(url, data=body, headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
        return json.loads(raw)

    def chat(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float = 0.7,
        max_tokens: int = 2048,
        response_format: dict[str, Any] | None = None,
        use_cache: bool = True,
    ) -> str:
        if (
            self.config.max_total_tokens is not None
            and self.usage.total_tokens >= self.config.max_total_tokens
        ):
            raise TokenBudgetExceeded(
                f"Token budget exceeded: {self.usage.total_tokens} >= {self.config.max_total_tokens}"
            )
        if not self.config.models:
            raise LLMClientError("No model configured in LLMConfig.models")

        primary_model = self.config.models[0]
        cache_key = self._cache_key(messages, temperature, max_tokens, primary_model, response_format)
        if use_cache:
            cached = self._read_cache(cache_key)
            if cached is not None:
                return cached

        url = self.config.base_url.rstrip("/") + "/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.config.api_key}",
        }

        last_err: Exception | None = None
        for model in self.config.models:
            payload: dict[str, Any] = {
                "model": model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
            }
            if response_format is not None:
                payload["response_format"] = response_format

            for attempt in range(self.config.max_retries):
                try:
                    data = self._transport(url, headers, payload, self.config.timeout)
                    choices = data.get("choices") or []
                    if not choices:
                        raise LLMClientError(f"Empty choices returned by model {model}")
                    msg = choices[0].get("message") or {}
                    content = str(msg.get("content") or "").strip()
                    reasoning = str(msg.get("reasoning_content") or "").strip()
                    if reasoning and "<think>" not in content:
                        content = f"<think>\n{reasoning}\n</think>\n\n{content}"
                    usage = data.get("usage") or {}
                    self.usage.add(
                        usage.get("prompt_tokens", 0),
                        usage.get("completion_tokens", 0),
                        usage.get("total_tokens"),
                    )
                    if use_cache:
                        self._write_cache(cache_key, content, model)
                    return content
                except urllib.error.HTTPError as exc:
                    last_err = exc
                    if exc.code == 404:
                        break  # immediately fall back to next model
                    if exc.code in (429, 500, 502, 503, 504) and attempt + 1 < self.config.max_retries:
                        time.sleep(self.config.retry_backoff * (2**attempt))
                        continue
                    break
                except Exception as exc:  # noqa: BLE001
                    last_err = exc
                    if attempt + 1 < self.config.max_retries:
                        time.sleep(self.config.retry_backoff * (2**attempt))
                        continue
                    break

        raise LLMClientError(f"All models failed ({self.config.models}): {last_err}") from last_err


def extract_json_object(text: str) -> dict[str, Any]:
    """Extract the first balanced JSON object from an LLM response (handles markdown fences)."""
    cleaned = text.strip()
    if "```" in cleaned:
        parts = cleaned.split("```")
        for part in parts[1::2]:
            candidate = part.strip()
            if candidate.lower().startswith("json"):
                candidate = candidate[4:].strip()
            if candidate.startswith("{"):
                try:
                    return json.loads(candidate)
                except json.JSONDecodeError:
                    pass
    start = cleaned.find("{")
    if start == -1:
        raise ValueError("No JSON object found in response")
    depth = 0
    in_str = False
    escaped = False
    for idx in range(start, len(cleaned)):
        ch = cleaned[idx]
        if in_str:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return json.loads(cleaned[start : idx + 1])
    raise ValueError("Unterminated JSON object in response")
