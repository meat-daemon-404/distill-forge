"""Module A.4: Zero-CDN Interactive Dataset & Eval Browser (Vercel DESIGN.md).

Reads any distilled JSONL asset produced by Module A and generates a single-file,
offline interactive HTML5/SVG dataset and evaluation explorer featuring:
- Vercel Light (`paper`) & Dark (`blueprint`) theme toggle with 1px structural hairlines
- Live KPI strip, interactive SVG domain breakdown bar chart, and judge score histogram
- Instant `/` fuzzy search across task IDs, titles, prompts, CoT reasoning, code, and tags
- Domain & difficulty filter pills + multi-field sort
- Master-detail CoT inspector showing `<think>` reasoning, Python solution, verified test
  assertions, 5-dimension judge rubric breakdown, and 1-click Copy ShareGPT / ChatML JSON
"""

from __future__ import annotations

import html
import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Sequence

from .export_hf import DEFAULT_SYSTEM_PROMPT
from .judge import DistilledRecord, load_distilled_jsonl


def _safe_json_for_script(obj: Any) -> str:
    raw = json.dumps(obj, ensure_ascii=False)
    return raw.replace("<", "\\u003c").replace(">", "\\u003e")


def build_browser_payload(
    records: Sequence[DistilledRecord],
    *,
    title: str = "Distill Forge — Verified CoT Dataset & Eval Browser",
    source_path: str = "",
) -> dict[str, Any]:
    """Aggregate summary telemetry and compact records for the browser UI."""
    total = len(records)
    verified_count = sum(1 for r in records if bool(r.verification.get("passed", False)))
    scores = [float(r.scores.get("overall", 0.0)) for r in records]
    avg_score = round(sum(scores) / total, 2) if total else 0.0
    min_score = round(min(scores), 2) if total else 0.0
    max_score = round(max(scores), 2) if total else 0.0

    total_tests = sum(int(r.verification.get("tests_total", len(r.tests))) for r in records)
    passed_tests = sum(int(r.verification.get("tests_passed", 0)) for r in records)
    runtimes = [float(r.verification.get("runtime_ms", 0.0)) for r in records]
    avg_runtime_ms = round(sum(runtimes) / total, 1) if total else 0.0
    locs = [int(r.verification.get("loc", len(r.code.splitlines()))) for r in records]
    avg_loc = round(sum(locs) / total, 1) if total else 0.0

    cat_records: dict[str, list[DistilledRecord]] = defaultdict(list)
    diff_counter: Counter[str] = Counter()
    for r in records:
        cat_records[r.category].append(r)
        diff_counter[r.difficulty] += 1

    categories = []
    for cat, grp in sorted(cat_records.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        cat_avg = round(sum(float(x.scores.get("overall", 0.0)) for x in grp) / len(grp), 2)
        categories.append(
            {
                "name": cat,
                "count": len(grp),
                "avg_score": cat_avg,
                "share": round(len(grp) * 100.0 / total, 1) if total else 0.0,
            }
        )

    bins = [
        ("<8.0", 0.0, 8.0),
        ("8.0–8.5", 8.0, 8.5),
        ("8.5–9.0", 8.5, 9.0),
        ("9.0–9.5", 9.0, 9.5),
        ("9.5–10.0", 9.5, 10.01),
    ]
    score_histogram = []
    for label, lo, hi in bins:
        cnt = sum(1 for s in scores if lo <= s < hi)
        score_histogram.append({"label": label, "count": cnt})

    serialized_records = [r.to_dict() for r in records]

    return {
        "meta": {
            "title": title,
            "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
            "source_path": source_path,
            "total_records": total,
            "verified_count": verified_count,
            "pass_rate_pct": round(verified_count * 100.0 / total, 1) if total else 0.0,
            "avg_score": avg_score,
            "min_score": min_score,
            "max_score": max_score,
            "total_tests": total_tests,
            "passed_tests": passed_tests,
            "avg_runtime_ms": avg_runtime_ms,
            "avg_loc": avg_loc,
            "unique_categories": len(categories),
            "system_prompt": DEFAULT_SYSTEM_PROMPT,
        },
        "categories": categories,
        "difficulties": dict(diff_counter),
        "score_histogram": score_histogram,
        "records": serialized_records,
    }


def render_dataset_browser_html(payload: dict[str, Any]) -> str:
    """Render a zero-CDN single-file interactive Dataset & Eval Browser."""
    meta = payload["meta"]
    title = html.escape(meta.get("title", "Distill Forge — Verified CoT Dataset & Eval Browser"))
    data_json = _safe_json_for_script(payload)

    return f"""<!DOCTYPE html>
<html lang="en" data-theme="paper">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
:root, [data-theme="paper"] {{
  --bg: #fafafa;
  --bg-elev: #ffffff;
  --bg-card: #ffffff;
  --bg-soft: #f5f5f5;
  --bg-hover: #f0f0f0;
  --border: #ebebeb;
  --border-strong: #c9c9c9;
  --ink: #171717;
  --ink-dim: #4d4d4d;
  --ink-faint: #888888;
  --primary: #171717;
  --on-primary: #ffffff;
  --accent: #0070f3;
  --accent-soft: #eef6ff;
  --cyan: #0891b2;
  --violet: #7928ca;
  --emerald: #0d9488;
  --emerald-soft: rgba(13, 148, 136, 0.10);
  --amber: #d97706;
  --rose: #e00;
  --grid-dot: rgba(23, 23, 23, 0.08);
  --shadow: 0 1px 1px rgba(0, 0, 0, 0.02), 0 2px 6px rgba(0, 0, 0, 0.05);
  --shadow-pop: 0 4px 16px rgba(0, 0, 0, 0.08), 0 0 0 1px #ebebeb;
  --code-bg: #f6f6f6;
}}
[data-theme="blueprint"] {{
  --bg: #000000;
  --bg-elev: #0a0a0a;
  --bg-card: #111111;
  --bg-soft: #171717;
  --bg-hover: #1d1d1d;
  --border: #262626;
  --border-strong: #404040;
  --ink: #ededed;
  --ink-dim: #a1a1a1;
  --ink-faint: #666666;
  --primary: #ededed;
  --on-primary: #000000;
  --accent: #3291ff;
  --accent-soft: rgba(50, 145, 255, 0.16);
  --cyan: #50e3c2;
  --violet: #a78bfa;
  --emerald: #50e3c2;
  --emerald-soft: rgba(80, 227, 194, 0.12);
  --amber: #f5a623;
  --rose: #ff4d4d;
  --grid-dot: rgba(255, 255, 255, 0.09);
  --shadow: 0 1px 2px rgba(0, 0, 0, 0.5), 0 0 0 1px #262626;
  --shadow-pop: 0 12px 32px rgba(0, 0, 0, 0.7), 0 0 0 1px #333333;
  --code-bg: #0a0a0a;
}}
* {{ box-sizing: border-box; }}
::selection {{ background: var(--primary); color: var(--on-primary); }}
html, body {{
  margin: 0; padding: 0; min-height: 100%;
  background: var(--bg); color: var(--ink);
  font-family: "Geist", "Inter", system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  font-feature-settings: "ss01", "ss02";
  font-size: 14px; line-height: 1.5;
  -webkit-font-smoothing: antialiased;
}}
code, pre, .mono {{
  font-family: "Geist Mono", ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
}}
.accent-line {{
  height: 2px; width: 100%;
  background: linear-gradient(90deg, #007cf0 0%, #00dfd8 32%, #7928ca 66%, #ff0080 86%, #f5a623 100%);
}}
.topbar {{
  position: sticky; top: 0; z-index: 40;
  height: 52px; padding: 0 24px;
  display: flex; align-items: center; gap: 14px;
  background: color-mix(in srgb, var(--bg-elev) 88%, transparent);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--border);
}}
.brand {{
  display: flex; align-items: center; gap: 9px;
  font-weight: 600; font-size: 13px; letter-spacing: -0.02em;
  white-space: nowrap;
}}
.brand-mark {{
  width: 16px; height: 16px; display: inline-flex; align-items: center; justify-content: center;
}}
.sep {{ color: var(--border-strong); font-weight: 400; }}
.crumb {{ color: var(--ink-dim); font-weight: 500; }}
.search-wrap {{
  flex: 1; max-width: 440px; margin-left: auto; position: relative;
}}
.search-wrap input {{
  width: 100%; height: 32px; padding: 0 46px 0 12px;
  border-radius: 6px; border: 1px solid var(--border);
  background: var(--bg-soft); color: var(--ink);
  font-size: 13px; outline: none;
  transition: border-color .15s, background .15s;
}}
.search-wrap input:focus {{
  border-color: var(--border-strong); background: var(--bg-elev);
}}
.kbd {{
  position: absolute; right: 8px; top: 50%; transform: translateY(-50%);
  font-size: 11px; color: var(--ink-faint);
  border: 1px solid var(--border); border-radius: 4px; padding: 1px 5px;
  background: var(--bg-elev);
}}
.select-ctrl {{
  height: 32px; padding: 0 10px;
  border-radius: 6px; border: 1px solid var(--border);
  background: var(--bg-elev); color: var(--ink);
  font-size: 12px; font-weight: 500; cursor: pointer;
}}
.btn {{
  height: 32px; padding: 0 12px;
  border-radius: 6px; border: 1px solid var(--border);
  background: var(--bg-elev); color: var(--ink);
  font-size: 12px; font-weight: 500; cursor: pointer;
  display: inline-flex; align-items: center; gap: 6px;
  transition: border-color .15s, background .15s, transform .1s;
  white-space: nowrap;
}}
.btn:hover {{ background: var(--bg-soft); border-color: var(--border-strong); }}
.btn:active {{ transform: translateY(1px); }}
.btn-primary {{
  background: var(--primary); color: var(--on-primary); border-color: var(--primary);
}}
.btn-primary:hover {{ opacity: 0.9; background: var(--primary); border-color: var(--primary); }}

.container {{
  max-width: 1440px; margin: 0 auto; padding: 24px 24px 48px;
}}
.hero {{
  display: flex; align-items: flex-end; justify-content: space-between; gap: 20px;
  flex-wrap: wrap; margin-bottom: 20px;
}}
.eyebrow {{
  font-size: 11px; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase;
  color: var(--accent); margin-bottom: 6px;
}}
.hero h1 {{
  margin: 0; font-size: 28px; font-weight: 600; letter-spacing: -0.04em; line-height: 1.15;
}}
.hero-sub {{
  margin: 6px 0 0; color: var(--ink-dim); font-size: 13px; max-width: 720px;
}}
.hero-meta {{
  display: flex; gap: 8px; flex-wrap: wrap; align-items: center;
}}
.pill-badge {{
  display: inline-flex; align-items: center; gap: 6px;
  padding: 4px 10px; border-radius: 999px;
  border: 1px solid var(--border); background: var(--bg-elev);
  font-size: 12px; color: var(--ink-dim);
}}
.dot-ok {{
  width: 7px; height: 7px; border-radius: 50%; background: var(--emerald);
}}

.kpi-grid {{
  display: grid; grid-template-columns: repeat(5, minmax(0, 1fr));
  border: 1px solid var(--border); border-radius: 8px;
  background: var(--bg-elev); overflow: hidden;
  box-shadow: var(--shadow); margin-bottom: 20px;
}}
.kpi-cell {{
  padding: 14px 18px; border-right: 1px solid var(--border);
}}
.kpi-cell:last-child {{ border-right: none; }}
.kpi-label {{
  font-size: 11px; color: var(--ink-faint); text-transform: uppercase; letter-spacing: 0.06em;
}}
.kpi-val {{
  font-size: 24px; font-weight: 600; letter-spacing: -0.03em; margin-top: 4px;
}}
.kpi-sub {{
  font-size: 12px; color: var(--ink-dim); margin-top: 2px;
}}

.charts-grid {{
  display: grid; grid-template-columns: 1.35fr 1fr; gap: 16px; margin-bottom: 20px;
}}
.panel {{
  border: 1px solid var(--border); border-radius: 8px;
  background: var(--bg-elev); box-shadow: var(--shadow);
  overflow: hidden;
}}
.panel-head {{
  padding: 12px 16px; border-bottom: 1px solid var(--border);
  display: flex; align-items: center; justify-content: space-between; gap: 10px;
}}
.panel-title {{
  font-size: 13px; font-weight: 600; letter-spacing: -0.01em;
}}
.panel-sub {{
  font-size: 11px; color: var(--ink-faint);
}}
.panel-body {{ padding: 14px 16px; }}

.filters-bar {{
  display: flex; flex-wrap: wrap; align-items: center; gap: 8px;
  padding: 12px 14px; margin-bottom: 16px;
  border: 1px solid var(--border); border-radius: 8px;
  background: var(--bg-elev);
}}
.filter-group-label {{
  font-size: 11px; font-weight: 600; letter-spacing: 0.06em; text-transform: uppercase;
  color: var(--ink-faint); margin-right: 4px;
}}
.chip {{
  height: 26px; padding: 0 10px; border-radius: 999px;
  border: 1px solid var(--border); background: var(--bg-soft);
  color: var(--ink-dim); font-size: 12px; font-weight: 500;
  cursor: pointer; display: inline-flex; align-items: center; gap: 5px;
  transition: all .12s;
}}
.chip:hover {{ border-color: var(--border-strong); color: var(--ink); }}
.chip.active {{
  background: var(--primary); color: var(--on-primary); border-color: var(--primary);
}}
.chip .cnt {{ opacity: 0.72; font-size: 11px; }}

.workspace {{
  display: grid; grid-template-columns: minmax(380px, 1fr) minmax(460px, 1.28fr);
  gap: 16px; align-items: start;
}}
.list-panel {{
  border: 1px solid var(--border); border-radius: 8px;
  background: var(--bg-elev); box-shadow: var(--shadow); overflow: hidden;
}}
.record-list {{
  max-height: 78vh; overflow-y: auto;
}}
.rec-row {{
  padding: 12px 16px; border-bottom: 1px solid var(--border);
  cursor: pointer; transition: background .12s;
  display: flex; flex-direction: column; gap: 6px;
}}
.rec-row:last-child {{ border-bottom: none; }}
.rec-row:hover {{ background: var(--bg-soft); }}
.rec-row.selected {{
  background: var(--accent-soft);
  box-shadow: inset 3px 0 0 var(--accent);
}}
.rec-top {{
  display: flex; align-items: center; justify-content: space-between; gap: 8px;
}}
.rec-title {{
  font-weight: 600; font-size: 13px; letter-spacing: -0.01em; color: var(--ink);
}}
.rec-meta {{
  display: flex; flex-wrap: wrap; align-items: center; gap: 6px; font-size: 11px;
}}
.badge {{
  padding: 1px 7px; border-radius: 4px; border: 1px solid var(--border);
  background: var(--bg-soft); color: var(--ink-dim); font-size: 11px;
}}
.badge-pass {{
  color: var(--emerald); background: var(--emerald-soft); border-color: transparent;
  font-weight: 600;
}}
.badge-diff-hard {{ color: var(--violet); }}
.badge-diff-medium {{ color: var(--accent); }}
.badge-diff-easy {{ color: var(--emerald); }}
.score-pill {{
  font-weight: 600; font-size: 12px; color: var(--ink);
  padding: 1px 8px; border-radius: 999px; border: 1px solid var(--border);
  background: var(--bg-card); white-space: nowrap;
}}

.inspector {{
  position: sticky; top: 68px;
  border: 1px solid var(--border); border-radius: 8px;
  background: var(--bg-elev); box-shadow: var(--shadow);
  max-height: calc(100vh - 84px); display: flex; flex-direction: column;
  overflow: hidden;
}}
.inspector-head {{
  padding: 14px 18px; border-bottom: 1px solid var(--border);
  display: flex; flex-direction: column; gap: 10px;
}}
.inspector-actions {{
  display: flex; flex-wrap: wrap; gap: 8px; align-items: center;
}}
.inspector-body {{
  padding: 16px 18px; overflow-y: auto; flex: 1;
  display: flex; flex-direction: column; gap: 16px;
}}
.section-label {{
  font-size: 11px; font-weight: 600; letter-spacing: 0.06em; text-transform: uppercase;
  color: var(--ink-faint); margin-bottom: 6px;
  display: flex; align-items: center; justify-content: space-between;
}}
.prompt-box {{
  padding: 12px 14px; border-radius: 6px; border: 1px solid var(--border);
  background: var(--bg-soft); font-size: 13px; color: var(--ink);
  white-space: pre-wrap;
}}
.rubric-grid {{
  display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 8px;
}}
.rubric-item {{
  padding: 8px 10px; border-radius: 6px; border: 1px solid var(--border);
  background: var(--bg-soft);
}}
.rubric-k {{ font-size: 10px; color: var(--ink-faint); text-transform: uppercase; letter-spacing: 0.04em; }}
.rubric-v {{ font-size: 15px; font-weight: 600; margin-top: 2px; }}

details.drawer {{
  border: 1px solid var(--border); border-radius: 6px; background: var(--bg-card);
  overflow: hidden;
}}
details.drawer summary {{
  padding: 10px 14px; cursor: pointer; font-weight: 600; font-size: 12px;
  background: var(--bg-soft); border-bottom: 1px solid transparent;
  display: flex; align-items: center; justify-content: space-between;
  user-select: none;
}}
details.drawer[open] summary {{
  border-bottom-color: var(--border);
}}
pre.code-block {{
  margin: 0; padding: 14px; background: var(--code-bg); color: var(--ink);
  font-size: 12px; line-height: 1.55; overflow-x: auto; white-space: pre-wrap;
  word-break: break-word;
}}
.test-list {{
  list-style: none; margin: 0; padding: 10px 14px;
  display: flex; flex-direction: column; gap: 6px;
}}
.test-item {{
  display: flex; align-items: flex-start; gap: 8px; font-size: 12px;
  padding: 6px 8px; border-radius: 4px; background: var(--bg-soft);
}}
.test-ok {{
  color: var(--emerald); font-weight: 700; flex-shrink: 0;
}}
.cat-bar-row {{
  cursor: pointer;
}}
.cat-bar-row:hover rect.bar-bg {{
  fill: var(--bg-soft);
}}

@media (max-width: 1024px) {{
  .kpi-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
  .charts-grid {{ grid-template-columns: 1fr; }}
  .workspace {{ grid-template-columns: 1fr; }}
  .inspector {{ position: static; max-height: none; }}
  .rubric-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
}}
</style>
</head>
<body>
<div class="accent-line"></div>
<header class="topbar">
  <div class="brand">
    <span class="brand-mark" aria-hidden="true">
      <svg width="14" height="14" viewBox="0 0 16 16" fill="currentColor">
        <path d="M8 1.5L15 14H1L8 1.5Z"></path>
      </svg>
    </span>
    <span>DISTILL FORGE</span>
    <span class="sep">/</span>
    <span class="crumb">DATASET &amp; EVAL BROWSER</span>
  </div>

  <div class="search-wrap">
    <input id="searchInput" type="search" placeholder="Search task_id, prompt, &lt;think&gt;, code, tags..." autocomplete="off">
    <span class="kbd mono">/</span>
  </div>

  <select id="sortSelect" class="select-ctrl" aria-label="Sort samples">
    <option value="score_desc">Score: High &rarr; Low</option>
    <option value="score_asc">Score: Low &rarr; High</option>
    <option value="runtime_asc">Runtime: Fast &rarr; Slow</option>
    <option value="loc_desc">LOC: Largest &rarr; Smallest</option>
    <option value="id_asc">Task ID: A &rarr; Z</option>
  </select>

  <button id="themeToggle" class="btn" type="button">Dark Theme</button>
</header>

<main class="container">
  <section class="hero">
    <div>
      <div class="eyebrow mono">MODULE A · PERMANENT OFFLINE COT ASSET</div>
      <h1>{title}</h1>
      <p class="hero-sub">
        Execution-verified Python reasoning trajectories, independent 5-axis rubric scores,
        and 1-click ShareGPT / ChatML training serialization. Zero external requests.
      </p>
    </div>
    <div class="hero-meta mono">
      <span class="pill-badge"><span class="dot-ok"></span> <span id="heroVerified">-</span></span>
      <span class="pill-badge" id="heroGenerated">-</span>
    </div>
  </section>

  <section class="kpi-grid" id="kpiGrid"></section>

  <section class="charts-grid">
    <div class="panel">
      <div class="panel-head">
        <div>
          <div class="panel-title">Domain Coverage Breakdown</div>
          <div class="panel-sub">Click any domain bar to filter samples</div>
        </div>
        <span class="panel-sub mono" id="domainSummary">-</span>
      </div>
      <div class="panel-body" id="domainChartWrap"></div>
    </div>

    <div class="panel">
      <div class="panel-head">
        <div>
          <div class="panel-title">Judge Score Histogram &amp; Rubric Profile</div>
          <div class="panel-sub">Overall distribution &amp; filtered mean sub-scores</div>
        </div>
        <span class="panel-sub mono" id="histSummary">-</span>
      </div>
      <div class="panel-body" id="histChartWrap"></div>
    </div>
  </section>

  <section class="filters-bar" id="filtersBar"></section>

  <section class="workspace">
    <div class="list-panel">
      <div class="panel-head">
        <div class="panel-title">Verified Trajectories (<span id="filteredCount">0</span>)</div>
        <div class="panel-sub mono" id="activeFilterLabel">All domains</div>
      </div>
      <div class="record-list" id="recordList"></div>
    </div>

    <aside class="inspector" id="inspector"></aside>
  </section>
</main>

<script id="dataset-data" type="application/json">{data_json}</script>
<script>
(function() {{
  const payload = JSON.parse(document.getElementById("dataset-data").textContent);
  const meta = payload.meta || {{}};
  const allRecords = payload.records || [];
  const categories = payload.categories || [];
  const scoreHistogram = payload.score_histogram || [];

  const state = {{
    theme: "paper",
    category: "ALL",
    difficulty: "ALL",
    search: "",
    sort: "score_desc",
    selectedId: allRecords.length ? allRecords[0].record_id : null
  }};

  const esc = (s) => String(s == null ? "" : s)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");

  function formatUserPrompt(r) {{
    const parts = ["### " + r.title, "", (r.prompt || "").trim()];
    if (r.entrypoint) {{
      parts.push("\\nImplement the entrypoint `" + r.entrypoint + "` in Python 3 (standard library only).");
    }}
    if (r.reference_complexity) {{
      parts.push("Target complexity: " + r.reference_complexity + ".");
    }}
    return parts.join("\\n");
  }}

  function formatAssistantOutput(r) {{
    return "<think>\\n" + (r.reasoning || "").trim() + "\\n</think>\\n\\n```python\\n" + (r.code || "").trim() + "\\n```";
  }}

  function toShareGPT(r) {{
    return {{
      id: r.record_id,
      conversations: [
        {{ from: "system", value: meta.system_prompt || "" }},
        {{ from: "human", value: formatUserPrompt(r) }},
        {{ from: "gpt", value: formatAssistantOutput(r) }}
      ],
      metadata: {{
        task_id: r.task_id,
        category: r.category,
        difficulty: r.difficulty,
        overall_score: (r.scores && r.scores.overall) || 0,
        verified: Boolean(r.verification && r.verification.passed)
      }}
    }};
  }}

  function toChatML(r) {{
    return {{
      id: r.record_id,
      messages: [
        {{ role: "system", content: meta.system_prompt || "" }},
        {{ role: "user", content: formatUserPrompt(r) }},
        {{ role: "assistant", content: formatAssistantOutput(r) }}
      ],
      metadata: {{
        task_id: r.task_id,
        category: r.category,
        difficulty: r.difficulty,
        overall_score: (r.scores && r.scores.overall) || 0,
        verified: Boolean(r.verification && r.verification.passed)
      }}
    }};
  }}

  function getFiltered() {{
    const q = state.search.trim().toLowerCase();
    let rows = allRecords.filter((r) => {{
      if (state.category !== "ALL" && r.category !== state.category) return false;
      if (state.difficulty !== "ALL" && r.difficulty !== state.difficulty) return false;
      if (!q) return true;
      const hay = (
        r.task_id + " " + r.title + " " + r.category + " " +
        r.prompt + " " + r.reasoning + " " + r.code + " " + (r.tags || []).join(" ")
      ).toLowerCase();
      return q.split(/\\s+/).every((tok) => hay.includes(tok));
    }});

    rows = rows.slice();
    rows.sort((a, b) => {{
      const sa = (a.scores && a.scores.overall) || 0;
      const sb = (b.scores && b.scores.overall) || 0;
      const ra = (a.verification && a.verification.runtime_ms) || 0;
      const rb = (b.verification && b.verification.runtime_ms) || 0;
      const la = (a.verification && a.verification.loc) || 0;
      const lb = (b.verification && b.verification.loc) || 0;
      if (state.sort === "score_desc") return sb - sa || a.task_id.localeCompare(b.task_id);
      if (state.sort === "score_asc") return sa - sb || a.task_id.localeCompare(b.task_id);
      if (state.sort === "runtime_asc") return ra - rb || sb - sa;
      if (state.sort === "loc_desc") return lb - la || sb - sa;
      return a.task_id.localeCompare(b.task_id);
    }});
    return rows;
  }}

  function renderHeroAndKPIs() {{
    document.getElementById("heroVerified").textContent =
      meta.verified_count + " / " + meta.total_records + " verified (" + meta.pass_rate_pct + "%)";
    document.getElementById("heroGenerated").textContent = meta.generated_at || "";

    const kpis = [
      {{ label: "Verified Samples", val: meta.total_records, sub: meta.verified_count + " passed isolation" }},
      {{ label: "Execution Pass Rate", val: meta.pass_rate_pct + "%", sub: meta.passed_tests + " / " + meta.total_tests + " assertions" }},
      {{ label: "Mean Judge Score", val: meta.avg_score.toFixed(2), sub: "range " + meta.min_score.toFixed(2) + " .. " + meta.max_score.toFixed(2) }},
      {{ label: "Unique Domains", val: meta.unique_categories, sub: "avg " + meta.avg_loc + " LOC / sample" }},
      {{ label: "Median Speed Profile", val: meta.avg_runtime_ms + " ms", sub: "avg subprocess verification" }}
    ];
    document.getElementById("kpiGrid").innerHTML = kpis.map((k) =>
      `<div class="kpi-cell">
        <div class="kpi-label mono">${{esc(k.label)}}</div>
        <div class="kpi-val">${{esc(k.val)}}</div>
        <div class="kpi-sub mono">${{esc(k.sub)}}</div>
      </div>`
    ).join("");
  }}

  function renderDomainChart() {{
    document.getElementById("domainSummary").textContent = categories.length + " domains";
    const maxCount = Math.max(1, ...categories.map((c) => c.count));
    const rowH = 24;
    const h = categories.length * rowH + 8;
    const labelW = 165;
    const chartW = 540;
    const barMaxW = chartW - labelW - 105;

    const rowsSvg = categories.map((c, idx) => {{
      const y = idx * rowH + 4;
      const w = Math.max(4, Math.round((c.count / maxCount) * barMaxW));
      const active = state.category === c.name;
      const fill = active ? "var(--accent)" : "var(--ink)";
      const opacity = state.category === "ALL" || active ? "0.92" : "0.28";
      return `<g class="cat-bar-row" data-cat="${{esc(c.name)}}" transform="translate(0,${{y}})">
        <rect class="bar-bg" x="0" y="0" width="${{chartW}}" height="${{rowH - 2}}" rx="4" fill="transparent"></rect>
        <text x="6" y="15" font-size="11" font-family="Geist Mono, monospace" fill="var(--ink-dim)">${{esc(c.name)}}</text>
        <rect x="${{labelW}}" y="5" width="${{w}}" height="12" rx="3" fill="${{fill}}" fill-opacity="${{opacity}}"></rect>
        <text x="${{labelW + w + 8}}" y="15" font-size="11" font-family="Geist Mono, monospace" fill="var(--ink)">${{c.count}} (${{c.avg_score.toFixed(2)}})</text>
      </g>`;
    }}).join("");

    document.getElementById("domainChartWrap").innerHTML =
      `<svg viewBox="0 0 ${{chartW}} ${{h}}" width="100%" style="display:block;overflow:visible">${{rowsSvg}}</svg>`;

    document.querySelectorAll(".cat-bar-row").forEach((el) => {{
      el.addEventListener("click", () => {{
        const cat = el.getAttribute("data-cat");
        state.category = (state.category === cat) ? "ALL" : cat;
        renderAll();
      }});
    }});
  }}

  function renderHistogram(filtered) {{
    document.getElementById("histSummary").textContent = "n=" + filtered.length + " active";
    const maxBin = Math.max(1, ...scoreHistogram.map((b) => b.count));
    const svgW = 420;
    const svgH = 148;
    const colW = 64;
    const gap = 14;
    const startX = 24;
    const baseY = 118;
    const maxBarH = 92;

    const bars = scoreHistogram.map((b, i) => {{
      const x = startX + i * (colW + gap);
      const bh = Math.max(2, Math.round((b.count / maxBin) * maxBarH));
      const y = baseY - bh;
      return `<g>
        <rect x="${{x}}" y="${{y}}" width="${{colW}}" height="${{bh}}" rx="4" fill="var(--accent)" fill-opacity="0.86"></rect>
        <text x="${{x + colW / 2}}" y="${{y - 5}}" text-anchor="middle" font-size="11" font-family="Geist Mono, monospace" fill="var(--ink)">${{b.count}}</text>
        <text x="${{x + colW / 2}}" y="${{baseY + 16}}" text-anchor="middle" font-size="10" font-family="Geist Mono, monospace" fill="var(--ink-dim)">${{esc(b.label)}}</text>
      </g>`;
    }}).join("");

    const dims = [
      ["correctness_alignment", "Correctness"],
      ["reasoning_clarity", "CoT Clarity"],
      ["algorithmic_optimality", "Optimality"],
      ["code_cleanliness", "Cleanliness"],
      ["edge_case_coverage", "Edge Cases"]
    ];
    const dimHtml = dims.map(([k, lbl]) => {{
      const avg = filtered.length
        ? (filtered.reduce((acc, r) => acc + ((r.scores && r.scores[k]) || 0), 0) / filtered.length).toFixed(2)
        : "0.00";
      return `<div class="rubric-item">
        <div class="rubric-k mono">${{lbl}}</div>
        <div class="rubric-v">${{avg}}</div>
      </div>`;
    }}).join("");

    document.getElementById("histChartWrap").innerHTML =
      `<svg viewBox="0 0 ${{svgW}} ${{svgH}}" width="100%" style="display:block;margin-bottom:12px">
        <line x1="16" y1="${{baseY}}" x2="${{svgW - 16}}" y2="${{baseY}}" stroke="var(--border-strong)" stroke-width="1"></line>
        ${{bars}}
      </svg>
      <div class="rubric-grid">${{dimHtml}}</div>`;
  }}

  function renderFilters() {{
    const diffCounts = payload.difficulties || {{}};
    const catChips = [`<button class="chip ${{state.category === "ALL" ? "active" : ""}}" data-filter-cat="ALL">All <span class="cnt mono">${{allRecords.length}}</span></button>`]
      .concat(categories.map((c) =>
        `<button class="chip ${{state.category === c.name ? "active" : ""}}" data-filter-cat="${{esc(c.name)}}">${{esc(c.name)}} <span class="cnt mono">${{c.count}}</span></button>`
      )).join("");

    const diffChips = ["ALL", "hard", "medium", "easy"].map((d) => {{
      const cnt = d === "ALL" ? allRecords.length : (diffCounts[d] || 0);
      return `<button class="chip ${{state.difficulty === d ? "active" : ""}}" data-filter-diff="${{d}}">${{d === "ALL" ? "All levels" : d}} <span class="cnt mono">${{cnt}}</span></button>`;
    }}).join("");

    document.getElementById("filtersBar").innerHTML =
      `<span class="filter-group-label mono">Domain</span>${{catChips}}
       <span class="filter-group-label mono" style="margin-left:10px">Difficulty</span>${{diffChips}}`;

    document.querySelectorAll("[data-filter-cat]").forEach((btn) => {{
      btn.addEventListener("click", () => {{
        state.category = btn.getAttribute("data-filter-cat");
        renderAll();
      }});
    }});
    document.querySelectorAll("[data-filter-diff]").forEach((btn) => {{
      btn.addEventListener("click", () => {{
        state.difficulty = btn.getAttribute("data-filter-diff");
        renderAll();
      }});
    }});
  }}

  function renderList(filtered) {{
    document.getElementById("filteredCount").textContent = String(filtered.length);
    document.getElementById("activeFilterLabel").textContent =
      (state.category === "ALL" ? "All domains" : state.category) +
      (state.difficulty === "ALL" ? "" : " · " + state.difficulty);

    if (!filtered.length) {{
      document.getElementById("recordList").innerHTML =
        `<div style="padding:28px;text-align:center;color:var(--ink-faint)">No distilled samples match the current search/filters.</div>`;
      return;
    }}

    if (!filtered.some((r) => r.record_id === state.selectedId)) {{
      state.selectedId = filtered[0].record_id;
    }}

    document.getElementById("recordList").innerHTML = filtered.map((r) => {{
      const v = r.verification || {{}};
      const sc = (r.scores && r.scores.overall) || 0;
      const sel = r.record_id === state.selectedId ? "selected" : "";
      const diffCls = "badge-diff-" + (r.difficulty || "medium");
      return `<div class="rec-row ${{sel}}" data-rec-id="${{esc(r.record_id)}}">
        <div class="rec-top">
          <div class="rec-title">${{esc(r.title)}}</div>
          <span class="score-pill mono">${{sc.toFixed(2)}}</span>
        </div>
        <div class="rec-meta mono">
          <span class="badge">${{esc(r.category)}}</span>
          <span class="badge ${{diffCls}}">${{esc(r.difficulty)}}</span>
          <span class="badge badge-pass">PASS ${{v.tests_passed || 0}}/${{v.tests_total || 0}}</span>
          <span style="color:var(--ink-faint)">${{v.runtime_ms || 0}}ms · ${{v.loc || 0}} LOC</span>
        </div>
      </div>`;
    }}).join("");

    document.querySelectorAll(".rec-row").forEach((el) => {{
      el.addEventListener("click", () => {{
        state.selectedId = el.getAttribute("data-rec-id");
        renderList(filtered);
        renderInspector(filtered);
      }});
    }});
  }}

  function copyWithFeedback(btn, text) {{
    const prev = btn.textContent;
    const done = () => {{
      btn.textContent = "Copied JSON";
      setTimeout(() => {{ btn.textContent = prev; }}, 1200);
    }};
    const fallbackCopy = () => {{
      window.__lastCopiedPayload = text;
      try {{
        const ta = document.createElement("textarea");
        ta.value = text;
        ta.style.position = "fixed";
        ta.style.opacity = "0";
        document.body.appendChild(ta);
        ta.select();
        document.execCommand("copy");
        document.body.removeChild(ta);
      }} catch (_e) {{}}
      done();
    }};
    if (navigator.clipboard && navigator.clipboard.writeText) {{
      navigator.clipboard.writeText(text).then(done).catch(fallbackCopy);
    }} else {{
      fallbackCopy();
    }}
  }}

  function renderInspector(filtered) {{
    const box = document.getElementById("inspector");
    const r = filtered.find((x) => x.record_id === state.selectedId) || filtered[0];
    if (!r) {{
      box.innerHTML = `<div style="padding:32px;text-align:center;color:var(--ink-faint)">Select a sample to inspect its verified CoT trajectory.</div>`;
      return;
    }}

    const v = r.verification || {{}};
    const s = r.scores || {{}};
    const tests = r.tests || [];

    box.innerHTML = `
      <div class="inspector-head">
        <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px">
          <div>
            <div class="eyebrow mono" style="margin-bottom:2px">${{esc(r.task_id)}} · ${{esc(r.entrypoint)}}()</div>
            <div style="font-size:16px;font-weight:600;letter-spacing:-0.02em">${{esc(r.title)}}</div>
          </div>
          <span class="score-pill mono" style="font-size:13px">${{(s.overall || 0).toFixed(2)}} / 10</span>
        </div>
        <div class="rec-meta mono">
          <span class="badge">${{esc(r.category)}}</span>
          <span class="badge">${{esc(r.difficulty)}}</span>
          <span class="badge badge-pass">VERIFIED ${{v.tests_passed || 0}}/${{v.tests_total || 0}}</span>
          <span class="badge">${{esc(r.reference_complexity || "O(N)")}}</span>
          <span class="badge">ast:${{esc((v.ast_fingerprint || "").slice(0, 10))}}</span>
        </div>
        <div class="inspector-actions">
          <button class="btn btn-primary" id="copyShareGPT" type="button">Copy ShareGPT JSON</button>
          <button class="btn" id="copyChatML" type="button">Copy ChatML JSON</button>
          <button class="btn" id="copyPython" type="button">Copy Python</button>
        </div>
      </div>

      <div class="inspector-body">
        <div>
          <div class="section-label mono"><span>Task Specification</span><span>${{esc(r.persona || "curated")}}</span></div>
          <div class="prompt-box">${{esc(r.prompt)}}</div>
        </div>

        <div class="rubric-grid">
          <div class="rubric-item"><div class="rubric-k mono">Correct</div><div class="rubric-v">${{(s.correctness_alignment || 0).toFixed(1)}}</div></div>
          <div class="rubric-item"><div class="rubric-k mono">CoT</div><div class="rubric-v">${{(s.reasoning_clarity || 0).toFixed(1)}}</div></div>
          <div class="rubric-item"><div class="rubric-k mono">Optimal</div><div class="rubric-v">${{(s.algorithmic_optimality || 0).toFixed(1)}}</div></div>
          <div class="rubric-item"><div class="rubric-k mono">Clean</div><div class="rubric-v">${{(s.code_cleanliness || 0).toFixed(1)}}</div></div>
          <div class="rubric-item"><div class="rubric-k mono">Edges</div><div class="rubric-v">${{(s.edge_case_coverage || 0).toFixed(1)}}</div></div>
        </div>

        <details class="drawer" open>
          <summary>&lt;think&gt; Chain-of-Thought Reasoning <span class="mono" style="color:var(--ink-faint)">${{r.reasoning.length}} chars</span></summary>
          <pre class="code-block">${{esc(r.reasoning)}}</pre>
        </details>

        <details class="drawer" open>
          <summary>Verified Python 3 Solution <span class="mono" style="color:var(--ink-faint)">${{v.loc || 0}} LOC · cc=${{v.cyclomatic_complexity || 1}}</span></summary>
          <pre class="code-block">${{esc(r.code)}}</pre>
        </details>

        <details class="drawer" open>
          <summary>Isolated Subprocess Assertions <span class="mono badge-pass">${{v.tests_passed || 0}}/${{v.tests_total || 0}} PASSED (${{v.runtime_ms || 0}}ms)</span></summary>
          <ul class="test-list">
            ${{tests.map((t) => `<li class="test-item mono"><span class="test-ok">&#10003;</span><span>${{esc(t)}}</span></li>`).join("")}}
          </ul>
        </details>
      </div>
    `;

    document.getElementById("copyShareGPT").addEventListener("click", function() {{
      copyWithFeedback(this, JSON.stringify(toShareGPT(r), null, 2));
    }});
    document.getElementById("copyChatML").addEventListener("click", function() {{
      copyWithFeedback(this, JSON.stringify(toChatML(r), null, 2));
    }});
    document.getElementById("copyPython").addEventListener("click", function() {{
      copyWithFeedback(this, r.code || "");
    }});
  }}

  function renderAll() {{
    const filtered = getFiltered();
    renderDomainChart();
    renderHistogram(filtered);
    renderFilters();
    renderList(filtered);
    renderInspector(filtered);
  }}

  document.getElementById("searchInput").addEventListener("input", (e) => {{
    state.search = e.target.value;
    renderAll();
  }});

  document.getElementById("sortSelect").addEventListener("change", (e) => {{
    state.sort = e.target.value;
    renderAll();
  }});

  document.getElementById("themeToggle").addEventListener("click", (e) => {{
    state.theme = state.theme === "paper" ? "blueprint" : "paper";
    document.documentElement.setAttribute("data-theme", state.theme);
    e.target.textContent = state.theme === "paper" ? "Dark Theme" : "Light Theme";
  }});

  document.addEventListener("keydown", (e) => {{
    if (e.key === "/" && document.activeElement !== document.getElementById("searchInput")) {{
      e.preventDefault();
      document.getElementById("searchInput").focus();
    }}
  }});

  renderHeroAndKPIs();
  renderAll();
}})();
</script>
</body>
</html>
"""


def build_dataset_browser(
    input_jsonl: Path,
    output_html: Path,
    *,
    title: str | None = None,
) -> dict[str, Any]:
    """Load a distilled JSONL dataset and build an offline interactive HTML browser."""
    records = load_distilled_jsonl(input_jsonl)
    resolved_title = title or f"Distill Forge — {input_jsonl.stem} ({len(records)} Verified CoT)"
    payload = build_browser_payload(
        records,
        title=resolved_title,
        source_path=str(input_jsonl),
    )
    rendered = render_dataset_browser_html(payload)
    output_html.parent.mkdir(parents=True, exist_ok=True)
    output_html.write_text(rendered, encoding="utf-8")
    return {
        "output_html": str(output_html),
        "total_records": payload["meta"]["total_records"],
        "verified_count": payload["meta"]["verified_count"],
        "avg_score": payload["meta"]["avg_score"],
        "unique_categories": payload["meta"]["unique_categories"],
    }
