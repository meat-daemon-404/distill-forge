"""Unit & integration tests for Module A.1 (dataset_gen + llm_client)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from distill_forge.dataset_gen import (
    SeedTask,
    SeedTaskGenerator,
    analyze_code_ast,
    parse_cot_and_code,
    run_distillation_pipeline,
    verify_solution,
)
from distill_forge.llm_client import (
    LLMConfig,
    OpenAICompatClient,
    TokenBudgetExceeded,
    extract_json_object,
)


def test_ast_analyzer_blocks_unsafe_imports_and_calls() -> None:
    bad_import = "import os\ndef f(x: int) -> int:\n    return x\n"
    info = analyze_code_ast(bad_import, "f")
    assert info["ast_valid"] is True
    assert info["safe_imports"] is False
    assert "forbidden import 'os'" in info["error"]

    bad_call = "def f(x: str):\n    return eval(x)\n"
    info2 = analyze_code_ast(bad_call, "f")
    assert info2["safe_imports"] is False
    assert "forbidden call 'eval()'" in info2["error"]


def test_ast_canonical_fingerprint_catches_alpha_renaming() -> None:
    code_a = (
        "def add_nums(a: int, b: int) -> int:\n"
        '    """Add two integers."""\n'
        "    total = a + b\n"
        "    return total\n"
    )
    code_b = (
        "def add_nums(x: int, y: int) -> int:\n"
        "    res = x + y\n"
        "    return res\n"
    )
    info_a = analyze_code_ast(code_a, "add_nums")
    info_b = analyze_code_ast(code_b, "add_nums")
    assert info_a["ast_valid"] and info_b["ast_valid"]
    assert info_a["ast_fingerprint"] == info_b["ast_fingerprint"]
    assert info_a["has_type_hints"] and info_a["has_docstring"]


def test_verify_solution_passes_fails_and_times_out() -> None:
    good_code = "def square(n: int) -> int:\n    return n * n\n"
    res = verify_solution(good_code, "square", ["assert square(3) == 9", "assert square(-4) == 16"])
    assert res.passed is True
    assert res.tests_passed == 2
    assert res.tests_total == 2

    wrong_code = "def square(n: int) -> int:\n    return n + n\n"
    res_bad = verify_solution(wrong_code, "square", ["assert square(2) == 4", "assert square(3) == 9"])
    assert res_bad.passed is False
    assert res_bad.tests_passed == 1
    assert res_bad.tests_total == 2

    missing_entry = "def other(n: int) -> int:\n    return n\n"
    res_miss = verify_solution(missing_entry, "square", ["assert square(2) == 4"])
    assert res_miss.passed is False
    assert res_miss.entrypoint_found is False

    loop_code = "def spin() -> int:\n    while True:\n        pass\n"
    res_to = verify_solution(loop_code, "spin", ["assert spin() == 0"], timeout_s=0.6)
    assert res_to.passed is False
    assert "timed out" in res_to.error.lower()


def test_parse_cot_and_code() -> None:
    raw = (
        "<think>\nStep 1: analyze O(n) invariant.\nStep 2: handle empty.\n</think>\n\n"
        "```python\ndef solve(x: int) -> int:\n    return x + 1\n```\n"
    )
    cot, code = parse_cot_and_code(raw)
    assert "O(n) invariant" in cot
    assert "def solve" in code


def test_llm_client_cache_budget_and_json_extract(tmp_path: Path) -> None:
    calls = {"n": 0}

    def fake_transport(url: str, headers: dict[str, str], payload: dict[str, Any], timeout: int) -> dict[str, Any]:
        calls["n"] += 1
        return {
            "choices": [{"message": {"content": '```json\n{"ok": true, "value": 42}\n```'}}],
            "usage": {"prompt_tokens": 30, "completion_tokens": 20, "total_tokens": 50},
        }

    cfg = LLMConfig(
        base_url="https://mock.local/v1",
        api_key="sk-test",
        models=("mock-model",),
        max_total_tokens=60,
        cache_dir=tmp_path / "cache",
    )
    client = OpenAICompatClient(cfg, transport=fake_transport)
    msgs = [{"role": "user", "content": "hi"}]
    out1 = client.chat(msgs, temperature=0.2)
    out2 = client.chat(msgs, temperature=0.2)  # cache hit
    assert out1 == out2
    assert calls["n"] == 1
    assert client.usage.cache_hits == 1
    assert extract_json_object(out1) == {"ok": True, "value": 42}

    # Second uncached call succeeds (50 < 60), third raises TokenBudgetExceeded (100 >= 60)
    client.chat([{"role": "user", "content": "second"}], temperature=0.2)
    assert client.usage.total_tokens == 100
    with pytest.raises(TokenBudgetExceeded):
        client.chat([{"role": "user", "content": "third"}], temperature=0.2)


def test_resumable_distillation_pipeline_with_mock_llm(tmp_path: Path) -> None:
    task = SeedTask(
        task_id="unit_double",
        category="arrays",
        difficulty="easy",
        title="Double Values",
        prompt="Return a list where each integer is doubled.",
        entrypoint="double_all",
        tests=["assert double_all([]) == []", "assert double_all([1, -2, 3]) == [2, -4, 6]"],
        reference_complexity="O(n) time",
    )
    call_count = {"n": 0}

    def fake_transport(url: str, headers: dict[str, str], payload: dict[str, Any], timeout: int) -> dict[str, Any]:
        call_count["n"] += 1
        body = (
            "<think>\n1. Map each element x to 2*x in O(n) time and O(n) space.\n"
            "2. Edge case: empty list returns [].\n</think>\n\n"
            "```python\nfrom typing import List\n\ndef double_all(nums: List[int]) -> List[int]:\n"
            '    """Double each integer."""\n'
            "    return [x * 2 for x in nums]\n```"
        )
        return {
            "choices": [{"message": {"content": body}}],
            "usage": {"prompt_tokens": 10, "completion_tokens": 30, "total_tokens": 40},
        }

    client = OpenAICompatClient(
        LLMConfig(base_url="https://mock/v1", api_key="k", models=("m1",)),
        transport=fake_transport,
    )
    ckpt = tmp_path / "candidates.jsonl"
    first = run_distillation_pipeline([task], llm=client, output_candidates_path=ckpt, num_paths=2, resume=True)
    assert len(first) == 2
    assert all(c.verification and c.verification.passed for c in first)
    assert call_count["n"] == 2

    # Second run resumes from checkpoint without calling LLM again
    second = run_distillation_pipeline([task], llm=client, output_candidates_path=ckpt, num_paths=2, resume=True)
    assert len(second) == 2
    assert call_count["n"] == 2

    # Round-trip seed JSONL save/load
    seed_file = tmp_path / "seeds.jsonl"
    SeedTaskGenerator.save_jsonl([task], seed_file)
    reloaded = SeedTaskGenerator.load_jsonl(seed_file)
    assert len(reloaded) == 1 and reloaded[0].task_id == "unit_double"
