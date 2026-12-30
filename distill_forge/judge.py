"""Module A.2: Independent LLM-as-Judge Scoring, Deduplication, and Top-K Selection.

Provides:
- IndependentJudge: scores verified CoT + Python solutions across 5 explicit dimensions
  (correctness_alignment, reasoning_clarity, algorithmic_optimality, code_cleanliness,
  edge_case_coverage). Runs either against an independent OpenAI-compatible judge LLM
  OR a deterministic rubric-based static/execution scorer for offline verification.
- DeduplicatorAndSelector: 3-stage deduplication (exact normalized code hash ->
  canonical AST fingerprint -> token shingle Jaccard similarity) followed by Top-K
  filtering per task and minimum quality threshold enforcement.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from .dataset_gen import CandidateSolution, verify_solution
from .llm_client import OpenAICompatClient, extract_json_object


@dataclass
class JudgeScore:
    correctness_alignment: float
    reasoning_clarity: float
    algorithmic_optimality: float
    code_cleanliness: float
    edge_case_coverage: float
    overall: float
    rationale: str
    judge_mode: str = "heuristic"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "JudgeScore":
        return cls(
            correctness_alignment=float(data["correctness_alignment"]),
            reasoning_clarity=float(data["reasoning_clarity"]),
            algorithmic_optimality=float(data["algorithmic_optimality"]),
            code_cleanliness=float(data["code_cleanliness"]),
            edge_case_coverage=float(data["edge_case_coverage"]),
            overall=float(data["overall"]),
            rationale=str(data.get("rationale", "")),
            judge_mode=str(data.get("judge_mode", "heuristic")),
        )


@dataclass
class DistilledRecord:
    record_id: str
    task_id: str
    category: str
    difficulty: str
    title: str
    prompt: str
    entrypoint: str
    persona: str
    model: str
    reasoning: str
    code: str
    tags: list[str]
    reference_complexity: str
    tests: list[str]
    verification: dict[str, Any]
    scores: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "DistilledRecord":
        return cls(**data)


class IndependentJudge:
    """Scores candidate CoT solutions using an independent LLM judge or deterministic rubric."""

    WEIGHTS = {
        "correctness_alignment": 0.30,
        "reasoning_clarity": 0.25,
        "algorithmic_optimality": 0.20,
        "code_cleanliness": 0.15,
        "edge_case_coverage": 0.10,
    }

    def __init__(self, llm: OpenAICompatClient | None = None) -> None:
        self.llm = llm

    def score(self, candidate: CandidateSolution, *, use_llm: bool = True) -> JudgeScore:
        if use_llm and self.llm is not None and self.llm.is_configured:
            return self._score_with_llm(candidate)
        return self._score_heuristic(candidate)

    def _weighted_overall(self, dims: dict[str, float]) -> float:
        total = sum(
            max(0.0, min(10.0, float(dims[k]))) * w for k, w in self.WEIGHTS.items()
        )
        return round(total, 3)

    def _score_with_llm(self, candidate: CandidateSolution) -> JudgeScore:
        assert self.llm is not None
        ver = candidate.verification.to_dict() if candidate.verification else {}
        messages = [
            {
                "role": "system",
                "content": (
                    "You are an independent strict code-distillation judge. Grade the Chain-of-Thought "
                    "and Python code on a 0-10 scale across 5 keys: correctness_alignment, "
                    "reasoning_clarity, algorithmic_optimality, code_cleanliness, edge_case_coverage, "
                    "plus a concise `rationale` string. Penalize shallow reasoning, hand-waving, or "
                    "mismatches between reasoning and code. Return strict JSON only."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Task: {candidate.title} ({candidate.difficulty}, {candidate.category})\n"
                    f"Target complexity: {candidate.reference_complexity}\n"
                    f"Prompt:\n{candidate.prompt}\n\n"
                    f"Execution verification: {json.dumps(ver, ensure_ascii=False)}\n\n"
                    f"Chain-of-Thought:\n{candidate.reasoning}\n\n"
                    f"Code:\n```python\n{candidate.code}\n```"
                ),
            },
        ]
        raw = self.llm.chat(messages, temperature=0.1, max_tokens=600)
        obj = extract_json_object(raw)
        dims = {k: float(obj.get(k, 5.0)) for k in self.WEIGHTS}
        if candidate.verification and not candidate.verification.passed:
            dims["correctness_alignment"] = min(dims["correctness_alignment"], 2.0)
        overall = self._weighted_overall(dims)
        return JudgeScore(
            **dims,
            overall=overall,
            rationale=str(obj.get("rationale", "LLM judge scored.")),
            judge_mode=f"llm:{self.llm.config.models[0]}",
        )

    def _score_heuristic(self, candidate: CandidateSolution) -> JudgeScore:
        ver = candidate.verification
        if ver is None and candidate.tests:
            ver = verify_solution(candidate.code, candidate.entrypoint, candidate.tests)
            candidate.verification = ver

        # 1. Correctness alignment
        if ver and ver.passed:
            correctness = 9.5 if ver.tests_total >= 4 else 8.8
        elif ver and ver.tests_total > 0:
            correctness = round(5.0 * (ver.tests_passed / ver.tests_total), 2)
        else:
            correctness = 2.0

        # 2. Reasoning clarity (length, structure, step markers, invariant/complexity vocabulary)
        cot = candidate.reasoning.strip()
        cot_words = len(cot.split())
        clarity = 5.0
        if cot_words >= 45:
            clarity += 1.5
        if cot_words >= 90:
            clarity += 1.0
        if re.search(r"(?:^|\n)\s*(?:\d+\.|-|\*)\s+", cot):
            clarity += 1.0
        if re.search(r"\b(invariant|recurrence|proof|induction|monotonic|optimal|state|transition|partition|subproblem)\b", cot, re.I):
            clarity += 0.8
        if re.search(r"\b(edge case|boundary|empty|degenerate|tie|negative|cycle|overflow|base case)\b", cot, re.I):
            clarity += 0.6
        clarity = min(9.8, round(clarity, 2))

        # 3. Algorithmic optimality (mentions Big-O time & space + fast execution)
        opt = 6.5
        if re.search(r"O\([^)]+\)", cot):
            opt += 1.8
        if re.search(r"\bspace\b", cot, re.I) and re.search(r"\btime\b", cot, re.I):
            opt += 0.8
        if ver and ver.passed and ver.runtime_ms < 250.0:
            opt += 0.5
        opt = min(9.8, round(opt, 2))

        # 4. Code cleanliness (AST valid, type hints, docstring, reasonable complexity/LOC)
        clean = 6.0
        if ver and ver.ast_valid and ver.safe_imports:
            clean += 1.2
        if ver and ver.has_type_hints:
            clean += 1.0
        if ver and ver.has_docstring:
            clean += 0.8
        if ver and 1 <= ver.cyclomatic_complexity <= 16:
            clean += 0.6
        elif ver and ver.cyclomatic_complexity > 24:
            clean -= 1.2
        clean = max(2.0, min(9.8, round(clean, 2)))

        # 5. Edge case coverage (tests passed count + boundary mentions in CoT/code)
        edge = 6.0
        if ver and ver.passed and ver.tests_total >= 5:
            edge += 2.0
        elif ver and ver.passed and ver.tests_total >= 3:
            edge += 1.2
        if re.search(r"\b(if not |len\([^)]+\) == 0|<= 1|empty|None|base case|edge)\b", candidate.code + " " + cot):
            edge += 1.2
        edge = min(9.8, round(edge, 2))

        dims = {
            "correctness_alignment": correctness,
            "reasoning_clarity": clarity,
            "algorithmic_optimality": opt,
            "code_cleanliness": clean,
            "edge_case_coverage": edge,
        }
        overall = self._weighted_overall(dims)
        rationale = (
            f"Verified {ver.tests_passed if ver else 0}/{ver.tests_total if ver else 0} tests "
            f"({ver.runtime_ms if ver else 0:.1f}ms), CoT={cot_words}w, "
            f"CC={ver.cyclomatic_complexity if ver else 0}, "
            f"typed={bool(ver and ver.has_type_hints)}."
        )
        return JudgeScore(**dims, overall=overall, rationale=rationale, judge_mode="heuristic")


def _normalized_code_hash(code: str) -> str:
    stripped = "\n".join(line.strip() for line in code.splitlines() if line.strip() and not line.strip().startswith("#"))
    return hashlib.sha256(stripped.encode("utf-8")).hexdigest()[:24]


def _normalized_prompt_hash(prompt: str) -> str:
    norm = re.sub(r"\s+", " ", prompt.strip().lower())
    return hashlib.sha256(norm.encode("utf-8")).hexdigest()[:24]


def _token_shingles(text: str, k: int = 4) -> set[tuple[str, ...]]:
    tokens = re.findall(r"[A-Za-z_]\w*|\d+|[^\sA-Za-z0-9_]", text.lower())
    if len(tokens) < k:
        return {tuple(tokens)} if tokens else set()
    return {tuple(tokens[i : i + k]) for i in range(len(tokens) - k + 1)}


def jaccard_similarity(a: set[Any], b: set[Any]) -> float:
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


@dataclass
class FilterStats:
    input_candidates: int = 0
    failed_verification: int = 0
    below_min_score: int = 0
    dedup_prompt_dup: int = 0
    dedup_exact_code: int = 0
    dedup_ast_clone: int = 0
    dedup_near_jaccard: int = 0
    dropped_by_topk: int = 0
    kept: int = 0

    def to_dict(self) -> dict[str, int]:
        return asdict(self)


def judge_dedup_and_filter(
    candidates: list[CandidateSolution],
    *,
    judge: IndependentJudge | None = None,
    use_llm_judge: bool = False,
    require_verified: bool = True,
    min_score: float = 7.5,
    top_k_per_task: int = 1,
    jaccard_threshold: float = 0.85,
) -> tuple[list[DistilledRecord], FilterStats]:
    """Score candidates, enforce verification/score gates, deduplicate, and select Top-K per task."""
    active_judge = judge or IndependentJudge()
    stats = FilterStats(input_candidates=len(candidates))

    scored_by_task: dict[str, list[tuple[CandidateSolution, JudgeScore]]] = defaultdict(list)

    for cand in candidates:
        if cand.verification is None and cand.tests:
            cand.verification = verify_solution(cand.code, cand.entrypoint, cand.tests)
        if require_verified and (cand.verification is None or not cand.verification.passed):
            stats.failed_verification += 1
            continue
        score = active_judge.score(cand, use_llm=use_llm_judge)
        if score.overall < min_score:
            stats.below_min_score += 1
            continue
        scored_by_task[cand.task_id].append((cand, score))

    seen_prompt_hashes: dict[str, str] = {}
    seen_code_hashes: set[str] = set()
    seen_ast_fps: set[str] = set()
    kept_shingles_by_task: dict[str, list[set[tuple[str, ...]]]] = defaultdict(list)
    records: list[DistilledRecord] = []

    for task_id in sorted(scored_by_task.keys()):
        ranked = sorted(
            scored_by_task[task_id],
            key=lambda item: (
                item[1].overall,
                -(item[0].verification.cyclomatic_complexity if item[0].verification else 99),
                len(item[0].reasoning),
            ),
            reverse=True,
        )
        task_kept = 0
        for cand, score in ranked:
            if task_kept >= top_k_per_task:
                stats.dropped_by_topk += 1
                continue

            prompt_hash = _normalized_prompt_hash(cand.prompt)
            prev_task = seen_prompt_hashes.get(prompt_hash)
            if prev_task is not None and prev_task != cand.task_id:
                stats.dedup_prompt_dup += 1
                continue

            code_hash = _normalized_code_hash(cand.code)
            if code_hash in seen_code_hashes:
                stats.dedup_exact_code += 1
                continue

            ast_fp = cand.verification.ast_fingerprint if cand.verification else ""
            if ast_fp and ast_fp in seen_ast_fps:
                stats.dedup_ast_clone += 1
                continue

            shingles = _token_shingles(cand.reasoning + "\n" + cand.code, k=4)
            if any(
                jaccard_similarity(shingles, prev) >= jaccard_threshold
                for prev in kept_shingles_by_task[task_id]
            ):
                stats.dedup_near_jaccard += 1
                continue

            seen_prompt_hashes.setdefault(prompt_hash, cand.task_id)
            seen_code_hashes.add(code_hash)
            if ast_fp:
                seen_ast_fps.add(ast_fp)
            kept_shingles_by_task[task_id].append(shingles)

            record_id = f"{cand.task_id}__p{cand.path_id}__{code_hash[:8]}"
            records.append(
                DistilledRecord(
                    record_id=record_id,
                    task_id=cand.task_id,
                    category=cand.category,
                    difficulty=cand.difficulty,
                    title=cand.title,
                    prompt=cand.prompt,
                    entrypoint=cand.entrypoint,
                    persona=cand.persona,
                    model=cand.model,
                    reasoning=cand.reasoning,
                    code=cand.code,
                    tags=list(cand.tags),
                    reference_complexity=cand.reference_complexity,
                    tests=list(cand.tests),
                    verification=cand.verification.to_dict() if cand.verification else {},
                    scores=score.to_dict(),
                )
            )
            task_kept += 1

    stats.kept = len(records)
    return records, stats


def save_distilled_jsonl(records: list[DistilledRecord], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        for rec in records:
            fh.write(json.dumps(rec.to_dict(), ensure_ascii=False) + "\n")


def load_distilled_jsonl(path: Path) -> list[DistilledRecord]:
    out: list[DistilledRecord] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        out.append(DistilledRecord.from_dict(json.loads(line)))
    return out
