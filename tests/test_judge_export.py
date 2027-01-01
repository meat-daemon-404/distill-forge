"""Unit & artifact verification tests for Module A.2 (judge.py) & A.3 (export_hf.py)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from distill_forge.cpp_verifier import find_cpp_compiler, verify_cpp20_program
from distill_forge.dataset_browser import build_dataset_browser
from distill_forge.dataset_gen import CandidateSolution, verify_solution
from distill_forge.export_hf import convert_record, export_dataset
from distill_forge.judge import (
    IndependentJudge,
    judge_dedup_and_filter,
    load_distilled_jsonl,
    save_distilled_jsonl,
)
from distill_forge.llm_client import LLMConfig, OpenAICompatClient

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _make_candidate(task_id: str, path_id: int, code: str, reasoning: str) -> CandidateSolution:
    tests = ["assert inc(0) == 1", "assert inc(5) == 6", "assert inc(-1) == 0", "assert inc(99) == 100"]
    ver = verify_solution(code, "inc", tests)
    return CandidateSolution(
        task_id=task_id,
        path_id=path_id,
        persona="algorithms-first",
        category="basics",
        difficulty="easy",
        title="Increment",
        prompt="Return x + 1.",
        entrypoint="inc",
        reasoning=reasoning,
        code=code,
        tests=tests,
        reference_complexity="O(1) time, O(1) space",
        verification=ver,
    )


def test_judge_dedup_exact_and_ast_clones_and_topk() -> None:
    rich_cot = (
        "1. Invariant: return x + 1 directly in O(1) time and O(1) space.\n"
        "2. Edge cases: zero, negative integers, large values work cleanly because Python ints have arbitrary precision."
    )
    c1 = _make_candidate("t1", 0, "def inc(x: int) -> int:\n    '''Add one.'''\n    return x + 1\n", rich_cot)
    # Alpha-renamed AST clone of c1
    c2 = _make_candidate("t1", 1, "def inc(v: int) -> int:\n    return v + 1\n", rich_cot + " Extra detail.")
    # Structurally distinct implementation
    c3 = _make_candidate(
        "t1",
        2,
        "def inc(x: int) -> int:\n    '''Add one via step.'''\n    step = 1\n    return x + step\n",
        "1. Allocate a unit offset step=1 and sum with x in O(1) time and O(1) space.\n2. Handles negative and zero inputs cleanly.",
    )
    # Failing implementation
    c_fail = _make_candidate("t1", 3, "def inc(x: int) -> int:\n    return x + 2\n", rich_cot)

    records, stats = judge_dedup_and_filter(
        [c1, c2, c3, c_fail],
        min_score=7.0,
        top_k_per_task=2,
        jaccard_threshold=0.90,
    )
    assert stats.failed_verification == 1
    assert stats.dedup_ast_clone >= 1
    assert len(records) == 2


def test_llm_judge_mode_with_mock_client() -> None:
    def fake_transport(url: str, headers: dict[str, str], payload: dict[str, Any], timeout: int) -> dict[str, Any]:
        payload_out = {
            "correctness_alignment": 9.5,
            "reasoning_clarity": 9.0,
            "algorithmic_optimality": 9.5,
            "code_cleanliness": 9.0,
            "edge_case_coverage": 8.5,
            "rationale": "Clear O(1) derivation and clean typed code.",
        }
        return {"choices": [{"message": {"content": json.dumps(payload_out)}}]}

    llm = OpenAICompatClient(
        LLMConfig(base_url="https://mock/v1", api_key="sk-judge", models=("judge-v1",)),
        transport=fake_transport,
    )
    c = _make_candidate("t1", 0, "def inc(x: int) -> int:\n    return x + 1\n", "O(1) time and space.")
    score = IndependentJudge(llm=llm).score(c, use_llm=True)
    assert score.judge_mode == "llm:judge-v1"
    assert score.overall > 9.0


def test_export_formats_and_splits(tmp_path: Path) -> None:
    cot = (
        "1. Invariant: return x + 1 in O(1) time and O(1) space.\n"
        "2. Edge cases: zero and negative integers."
    )
    cands = []
    for i in range(1, 7):
        cand = _make_candidate(
            f"task_{i}",
            0,
            f"def inc(x: int) -> int:\n    '''Add 1 (variant {i}).'''\n    delta = {i} - {i - 1}\n    return x + delta\n",
            cot + f" Note {i}.",
        )
        cand.prompt = f"Return x + 1 (variant {i})."
        cands.append(cand)
    records, _ = judge_dedup_and_filter(cands, min_score=7.0, top_k_per_task=1, jaccard_threshold=0.99)
    # All have distinct constant expressions so all 6 survive
    assert len(records) == 6
    src_jsonl = tmp_path / "distilled.jsonl"
    save_distilled_jsonl(records, src_jsonl)

    for fmt in ("sharegpt", "chatml", "alpaca", "hf"):
        row = convert_record(records[0], fmt=fmt, reasoning_tags=True)
        if fmt == "sharegpt":
            assert len(row["conversations"]) == 3
            assert "<think>" in row["conversations"][2]["value"]
        elif fmt == "chatml":
            assert len(row["messages"]) == 3
            assert row["messages"][1]["role"] == "user"
        elif fmt == "alpaca":
            assert "instruction" in row and "output" in row
        else:
            assert "reasoning" in row and "code" in row

    summary = export_dataset(src_jsonl, tmp_path / "out_sg", fmt="sharegpt", val_ratio=0.2)
    assert summary["total"] == 6
    assert summary["train"] + summary["val"] == 6
    assert Path(summary["dataset_info"]).exists()
    assert Path(summary["dataset_card"]).exists()


def test_prompt_hash_deduplication() -> None:
    cot = (
        "1. Invariant: increment input integer by one in O(1) time and O(1) space.\n"
        "2. Edge cases: zero, negative numbers, and large ints work without overflow."
    )
    c1 = _make_candidate(
        "dup_prompt_a",
        0,
        "def inc(x: int) -> int:\n    '''Add one.'''\n    return x + 1\n",
        cot,
    )
    # Different task_id & distinct AST, but whitespace/casing-normalized identical prompt
    c2 = _make_candidate(
        "dup_prompt_b",
        0,
        "def inc(x: int) -> int:\n    '''Add one via step.'''\n    step = 1\n    return x + step\n",
        cot + " Variant wording.",
    )
    c2.prompt = "  Return   x  +  1.  "
    records, stats = judge_dedup_and_filter([c1, c2], min_score=7.0, top_k_per_task=1, jaccard_threshold=0.95)
    assert stats.dedup_prompt_dup == 1
    assert len(records) == 1


@pytest.mark.skipif(find_cpp_compiler() is None, reason="C++20 g++ compiler not installed")
def test_cpp20_verifier_and_companion_seeds() -> None:
    src = (
        "#include <cassert>\n#include <iostream>\n#include <span>\n#include <vector>\n"
        "int main() { std::vector<int> v{1,2,3}; std::span<const int> sp(v); "
        'assert(sp.size() == 3); std::cout << "passed\\n"; return 0; }\n'
    )
    res = verify_cpp20_program(src)
    assert res.compiled is True and res.passed is True
    assert res.exit_code == 0 and "passed" in res.stdout

    cpp_jsonl = PROJECT_ROOT / "artifacts" / "sample_distilled_cpp20_cot.jsonl"
    if cpp_jsonl.exists():
        rows = [json.loads(line) for line in cpp_jsonl.read_text(encoding="utf-8").splitlines() if line.strip()]
        assert len(rows) >= 200
        assert all(r["verification"]["passed"] is True and r["verification"]["exit_code"] == 0 for r in rows)


def test_real_curated_starter_dataset_artifact_and_lora_config() -> None:
    artifact = PROJECT_ROOT / "artifacts" / "sample_distilled_coding_cot.jsonl"
    assert artifact.exists(), "Expected artifacts/sample_distilled_coding_cot.jsonl to be generated"
    records = load_distilled_jsonl(artifact)
    assert len(records) >= 1800, f"Expected >=1800 verified samples, got {len(records)}"

    seen_fps: set[str] = set()
    for rec in records:
        assert rec.verification.get("passed") is True, f"{rec.task_id} not verified"
        assert rec.verification.get("exit_code") == 0, f"{rec.task_id} non-zero exit_code"
        assert "passed" in rec.verification.get("stdout", ""), f"{rec.task_id} missing pass stdout"
        assert rec.scores.get("overall", 0.0) >= 8.0
        assert len(rec.reasoning.split()) >= 35
        fp = rec.verification.get("ast_fingerprint", "")
        assert fp and fp not in seen_fps
        seen_fps.add(fp)

    # Spot-check live re-execution of first, middle, and last records from disk
    for idx in (0, len(records) // 2, len(records) - 1):
        rec = records[idx]
        ver = verify_solution(rec.code, rec.entrypoint, rec.tests, timeout_s=5.0)
        assert ver.passed is True, f"Live re-verification failed for {rec.task_id}: {ver.error}"

    lora_cfg = PROJECT_ROOT / "configs" / "lora_qwen_7b.yaml"
    assert lora_cfg.exists()
    cfg_text = lora_cfg.read_text(encoding="utf-8")
    assert "Qwen/Qwen2.5-Coder-7B-Instruct" in cfg_text
    assert "finetuning_type: lora" in cfg_text
    assert "distill_forge_coding_cot" in cfg_text


def test_dataset_browser_generation_and_zero_cdn(tmp_path: Path) -> None:
    artifact = PROJECT_ROOT / "artifacts" / "sample_distilled_coding_cot.jsonl"
    browser_html = PROJECT_ROOT / "artifacts" / "dataset-browser.html"
    assert browser_html.exists(), "Expected artifacts/dataset-browser.html to be generated"

    out = tmp_path / "browser_smoke.html"
    summary = build_dataset_browser(artifact, out)
    assert summary["total_records"] >= 1800
    assert summary["verified_count"] == summary["total_records"]

    html_text = out.read_text(encoding="utf-8")
    assert "DISTILL FORGE" in html_text
    assert "Copy ShareGPT JSON" in html_text
    assert "Copy ChatML JSON" in html_text
    import re
    shell_html = re.sub(r'<script id="dataset-data" type="application/json">.*?</script>', "", html_text, flags=re.S)
    assert "https://" not in shell_html and "http://" not in shell_html
    assert not re.search(r"<(script|link|img)[^>]+(src|href)\s*=\s*['\"]https?://", html_text, re.I)


def test_docs_pages_landing_hub_zero_cdn() -> None:
    pages_dir = PROJECT_ROOT / "docs_pages"
    index_html = pages_dir / "index.html"
    assert (pages_dir / ".nojekyll").exists()
    assert index_html.exists()
    txt = index_html.read_text(encoding="utf-8")
    for expected in (
        "dataset-browser.html",
        "portal.html",
        "repo2gal-anatomy.html",
        "lora_qwen_7b.yaml",
        "1,824",
        "242",
        "reel-craft",
        "droid-body",
        "memory-atlas",
        "review-stage",
        "repro-capsule",
        "agent-blackbox",
        "veriweb",
        "agent-guardrail-suite",
        "testimony-zero-winter-express",
    ):
        assert expected in txt
    import re
    assert not re.search(r"<(script|link|img)[^>]+(src|href)\s*=\s*['\"]https?://", txt, re.I)
