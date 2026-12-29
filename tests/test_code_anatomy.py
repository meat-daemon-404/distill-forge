"""Unit & live artifact verification tests for Module B (code_anatomy.py)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from distill_forge.code_anatomy import RepoAnalyzer, build_codebase_anatomy
from distill_forge.llm_client import LLMConfig, OpenAICompatClient
from distill_forge.portal import build_explore_portal

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _write_sample_repo(root: Path, *, with_cycle: bool = False) -> None:
    (root / "pyproject.toml").write_text(
        '[project]\nname = "demo-pkg"\nversion = "1.2.3"\ndescription = "Demo package"\n'
        '[project.scripts]\ndemo = "demo_pkg.cli:main"\n',
        encoding="utf-8",
    )
    (root / "README.md").write_text(
        "# Demo Pkg\n\nA crisp demo repository for anatomy testing.\n\n## Architecture\nLayered.\n",
        encoding="utf-8",
    )
    pkg = root / "demo_pkg"
    pkg.mkdir()
    (pkg / "__init__.py").write_text('"""Demo package root."""\n__version__ = "1.2.3"\n', encoding="utf-8")
    (pkg / "errors.py").write_text(
        '"""Custom errors."""\n\nclass DemoError(RuntimeError):\n    """Base error."""\n',
        encoding="utf-8",
    )
    core_extra = "from .pipeline import run_all\n" if with_cycle else ""
    (pkg / "core.py").write_text(
        '"""Core transformer."""\n'
        "from dataclasses import dataclass\n"
        "from .errors import DemoError\n"
        f"{core_extra}\n"
        "@dataclass\n"
        "class Item:\n"
        '    """Domain item."""\n'
        "    value: int\n\n"
        "def transform(item: Item) -> int:\n"
        '    """Double item value."""\n'
        "    if item.value < 0:\n"
        "        raise DemoError('neg')\n"
        "    return item.value * 2\n",
        encoding="utf-8",
    )
    (pkg / "pipeline.py").write_text(
        '"""Pipeline orchestrator."""\n'
        "from .core import Item, transform\n\n"
        "def run_all(n: int) -> int:\n"
        '    """Execute end-to-end flow."""\n'
        "    return transform(Item(n))\n",
        encoding="utf-8",
    )
    (pkg / "cli.py").write_text(
        '"""CLI entrypoint."""\n'
        "from .pipeline import run_all\n\n"
        "def main() -> int:\n"
        '    """Launch CLI."""\n'
        "    return run_all(7)\n\n"
        'if __name__ == "__main__":\n'
        "    main()\n",
        encoding="utf-8",
    )
    tests = root / "tests"
    tests.mkdir()
    (tests / "test_core.py").write_text(
        "from demo_pkg.core import Item, transform\n\ndef test_transform():\n    assert transform(Item(3)) == 6\n",
        encoding="utf-8",
    )


def test_repo_analyzer_dag_callgraph_and_tests(tmp_path: Path) -> None:
    _write_sample_repo(tmp_path, with_cycle=False)
    ir = RepoAnalyzer(tmp_path).analyze()

    assert ir["meta"]["repo_name"] == "demo-pkg"
    assert ir["meta"]["version"] == "1.2.3"
    assert ir["cycles"] == []
    assert "demo_pkg.cli" in ir["modules"]
    assert "demo_pkg.pipeline" in ir["modules"]
    assert "demo_pkg.core" in ir["modules"]
    assert "demo_pkg.errors" in ir["modules"]

    assert ir["modules"]["demo_pkg.cli"]["layer"] == "Entry / CLI"
    assert ir["modules"]["demo_pkg.pipeline"]["layer"] == "Orchestration"
    assert "demo_pkg.pipeline" in ir["modules"]["demo_pkg.cli"]["internal_imports"]
    assert "demo_pkg.cli" in ir["modules"]["demo_pkg.pipeline"]["imported_by"]
    assert ir["modules"]["demo_pkg.core"]["test_count"] == 1

    edge_pairs = {(e["source"], e["target"]) for e in ir["call_graph"]["edges"]}
    assert ("demo_pkg.cli.main", "demo_pkg.pipeline.run_all") in edge_pairs
    assert ("demo_pkg.pipeline.run_all", "demo_pkg.core.transform") in edge_pairs
    assert len(ir["flows"]) >= 1
    assert any(g["term"] == "Item" and g["kind"] == "Data Contract" for g in ir["glossary"])


def test_repo_analyzer_detects_import_cycles(tmp_path: Path) -> None:
    _write_sample_repo(tmp_path, with_cycle=True)
    ir = RepoAnalyzer(tmp_path).analyze()
    assert len(ir["cycles"]) == 1
    assert set(ir["cycles"][0]) == {"demo_pkg.core", "demo_pkg.pipeline"}


def test_build_codebase_anatomy_html_zero_cdn_and_llm_enrichment(tmp_path: Path) -> None:
    _write_sample_repo(tmp_path, with_cycle=False)

    def fake_transport(url: str, headers: dict[str, str], payload: dict[str, Any], timeout: int) -> dict[str, Any]:
        user_text = payload["messages"][-1]["content"]
        if "Module:" in user_text:
            return {"choices": [{"message": {"content": '{"summary": "LLM enriched responsibility summary."}'}}]}
        return {"choices": [{"message": {"content": '{"notes": ["LLM architectural insight #1."]}'}}]}

    llm = OpenAICompatClient(
        LLMConfig(base_url="https://mock/v1", api_key="sk-anat", models=("arch-llm",)),
        transport=fake_transport,
    )
    out_html = tmp_path / "anatomy.html"
    out_json = tmp_path / "anatomy.json"
    res = build_codebase_anatomy(tmp_path, out_html, llm=llm, use_llm=True, output_json=out_json)

    assert out_html.exists() and out_json.exists()
    assert res["enrichment_mode"] == "llm-multipass:arch-llm"
    html_text = out_html.read_text(encoding="utf-8")
    assert "LLM enriched responsibility summary." in html_text
    assert not re.findall(r'<(?:script|link)[^>]+(?:src|href)=["\']https?://', html_text, re.I)


def test_live_repo2gal_anatomy_artifact() -> None:
    artifact = PROJECT_ROOT / "artifacts" / "repo2gal-anatomy.html"
    assert artifact.exists(), "Expected artifacts/repo2gal-anatomy.html to be generated"
    html_text = artifact.read_text(encoding="utf-8")
    assert len(html_text) > 50_000
    assert not re.findall(r'<(?:script|link)[^>]+(?:src|href)=["\']https?://', html_text, re.I)

    m = re.search(r'<script id="anatomy-data" type="application/json">(.*?)</script>', html_text, re.S)
    assert m is not None
    ir = json.loads(m.group(1))
    assert ir["meta"]["repo_name"] == "repo2gal"
    assert ir["meta"]["stats"]["modules"] >= 14
    assert "repo2gal.pipeline" in ir["modules"]
    assert "repo2gal.cli" in ir["modules"]
    assert "repo2gal.director" in ir["modules"]
    assert ir["cycles"] == []
    assert len(ir["flows"]) >= 2
    assert len(ir["glossary"]) >= 10


def test_build_explore_portal_unit(tmp_path: Path) -> None:
    repo_a = tmp_path / "repo_alpha"
    repo_b = tmp_path / "repo_beta"
    repo_a.mkdir()
    repo_b.mkdir()
    _write_sample_repo(repo_a, with_cycle=False)
    _write_sample_repo(repo_b, with_cycle=False)
    (repo_b / "pyproject.toml").write_text(
        '[project]\nname = "beta-pkg"\nversion = "0.5.0"\ndescription = "Beta package"\n',
        encoding="utf-8",
    )

    portal_html = tmp_path / "out" / "portal.html"
    res = build_explore_portal([repo_a, repo_b], portal_html)
    assert res["repo_count"] == 2
    assert portal_html.exists()
    for r in res["repos"]:
        assert (portal_html.parent / r["relative_html"]).exists()
    text = portal_html.read_text(encoding="utf-8")
    assert not re.findall(r'<(?:script|link)[^>]+(?:src|href)=["\']https?://', text, re.I)
    m = re.search(r'<script id="portal-data" type="application/json">(.*?)</script>', text, re.S)
    assert m is not None
    pdata = json.loads(m.group(1))
    assert pdata["meta"]["repo_count"] == 2
    assert {r["name"] for r in pdata["repos"]} == {"demo-pkg", "beta-pkg"}


def test_live_explore_lab_portal_artifact() -> None:
    portal_path = PROJECT_ROOT / "artifacts" / "explore-lab-portal.html"
    assert portal_path.exists(), "Expected artifacts/explore-lab-portal.html to be generated"
    html_text = portal_path.read_text(encoding="utf-8")
    assert not re.findall(r'<(?:script|link)[^>]+(?:src|href)=["\']https?://', html_text, re.I)

    m = re.search(r'<script id="portal-data" type="application/json">(.*?)</script>', html_text, re.S)
    assert m is not None
    pdata = json.loads(m.group(1))
    assert pdata["meta"]["repo_count"] == 5
    names = {r["name"] for r in pdata["repos"]}
    assert {"repo2gal", "santa-2026-evolve", "lean-hunter", "agent-guardrail-suite", "distill-forge"} <= names
    assert pdata["totals"]["modules"] >= 50
    assert pdata["totals"]["total_loc"] >= 20_000
    for r in pdata["repos"]:
        linked = portal_path.parent / r["relative_html"]
        assert linked.exists(), f"Missing linked anatomy HTML: {linked}"
