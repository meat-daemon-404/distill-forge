"""Multi-Repo Explore Lab Portal Generator (Module B extension).

Styled after Vercel's developer-documentation design system (see DESIGN.md):
- Stark monochrome Light (`paper`) & Dark (`blueprint`) themes with 1px hairline
  structural grids, subtle stacked shadows, and Develop/Preview/Ship top accent line.
- Lab-wide KPI strip & cross-repo comparison matrix
- Cross-repo instant symbol/module search (`/`)
- Interactive inline Architecture Graph & Module Inspector switcher across all repos
- Direct relative links to each repository's full standalone DeepWiki anatomy HTML
"""

from __future__ import annotations

import html
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Sequence

from .anatomy_html import render_anatomy_html
from .code_anatomy import DEFAULT_EXCLUDED_DIRS, MultiPassSummarizer, RepoAnalyzer
from .llm_client import OpenAICompatClient


def _slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug or "repo"


def _safe_json_for_script(obj: Any) -> str:
    raw = json.dumps(obj, ensure_ascii=False)
    return raw.replace("<", "\\u003c").replace(">", "\\u003e")


def render_portal_html(portal_data: dict[str, Any]) -> str:
    """Render a zero-CDN single-file interactive Explore Lab Architecture Portal."""
    meta = portal_data["meta"]
    title = html.escape(meta.get("title", "Explore Lab — Multi-Repo Architecture Portal"))
    data_json = _safe_json_for_script(portal_data)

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
  --bg-hover: #f5f5f5;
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
  --rose: #e00;
  --grid-dot: rgba(23, 23, 23, 0.08);
  --shadow: 0 1px 1px rgba(0, 0, 0, 0.02), 0 2px 6px rgba(0, 0, 0, 0.05);
  --shadow-pop: 0 4px 16px rgba(0, 0, 0, 0.08), 0 0 0 1px #ebebeb;
}}
[data-theme="blueprint"] {{
  --bg: #000000;
  --bg-elev: #0a0a0a;
  --bg-card: #111111;
  --bg-soft: #171717;
  --bg-hover: #1a1a1a;
  --border: #262626;
  --border-strong: #404040;
  --ink: #ededed;
  --ink-dim: #a1a1a1;
  --ink-faint: #666666;
  --primary: #ededed;
  --on-primary: #000000;
  --accent: #3291ff;
  --accent-soft: rgba(0, 112, 243, 0.16);
  --cyan: #50e3c2;
  --violet: #a78bfa;
  --rose: #ff4d4d;
  --grid-dot: rgba(255, 255, 255, 0.09);
  --shadow: 0 1px 2px rgba(0, 0, 0, 0.5), 0 0 0 1px #262626;
  --shadow-pop: 0 12px 32px rgba(0, 0, 0, 0.7), 0 0 0 1px #333333;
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
code, .mono {{
  font-family: "Geist Mono", ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
}}
header.topbar {{
  position: sticky; top: 0; z-index: 30;
  display: flex; align-items: center; justify-content: space-between; gap: 14px;
  padding: 11px 24px; background: var(--bg-elev); border-bottom: 1px solid var(--border);
}}
header.topbar::before {{
  content: ""; position: absolute; top: 0; left: 0; right: 0; height: 2px;
  background: linear-gradient(90deg, #007cf0, #00dfd8, #7928ca, #ff0080, #f5a623);
}}
.brand {{ display: flex; align-items: center; gap: 10px; }}
.brand-mark {{
  width: 28px; height: 28px; border-radius: 6px;
  background: var(--primary); color: var(--on-primary);
  display: grid; place-items: center; font-weight: 600; font-size: 12px; letter-spacing: -0.04em;
}}
.brand-title {{ font-weight: 600; font-size: 15.5px; letter-spacing: -0.03em; }}
.badge {{
  display: inline-flex; align-items: center; gap: 4px;
  padding: 2px 8px; border-radius: 9999px; font-size: 11px; font-weight: 500;
  font-family: "Geist Mono", ui-monospace, monospace;
  border: 1px solid var(--border); background: var(--bg-soft); color: var(--ink-dim);
  white-space: nowrap;
}}
.badge.ok {{ border-color: rgba(0, 112, 243, 0.35); color: var(--accent); background: var(--accent-soft); }}
.badge.warn {{ border-color: rgba(238, 0, 0, 0.35); color: var(--rose); }}
.badge.accent {{ border-color: var(--border-strong); color: var(--ink); background: var(--bg-card); }}
.topbar-right {{ display: flex; align-items: center; gap: 10px; }}
.search-box {{ position: relative; }}
.search-box input {{
  width: 260px; height: 32px; padding: 0 28px 0 10px; border-radius: 6px;
  border: 1px solid var(--border); background: var(--bg); color: var(--ink);
  font-size: 12.5px; outline: none; transition: border-color 0.14s;
}}
.search-box input:focus {{ border-color: var(--border-strong); }}
.search-kbd {{
  position: absolute; right: 8px; top: 7px; font-size: 10px; color: var(--ink-faint);
  font-family: "Geist Mono", ui-monospace, monospace;
  border: 1px solid var(--border); padding: 0 4px; border-radius: 4px;
  background: var(--bg-elev);
}}
.search-results {{
  position: absolute; top: 38px; right: 0; width: 420px; max-height: 380px; overflow-y: auto;
  background: var(--bg-elev); border: 1px solid var(--border); border-radius: 8px;
  box-shadow: var(--shadow-pop); display: none; z-index: 50;
}}
.search-results.open {{ display: block; }}
.sr-item {{ padding: 9px 12px; border-bottom: 1px solid var(--border); cursor: pointer; }}
.sr-item:hover {{ background: var(--bg-hover); }}
.btn {{
  height: 30px; padding: 0 11px; border-radius: 6px; border: 1px solid var(--border);
  background: var(--bg-card); color: var(--ink); cursor: pointer;
  font-size: 12px; font-weight: 500; text-decoration: none;
  display: inline-flex; align-items: center; gap: 5px;
  transition: background 0.14s, border-color 0.14s; white-space: nowrap;
}}
.btn:hover {{ background: var(--bg-soft); border-color: var(--border-strong); }}
.btn.primary {{ background: var(--primary); color: var(--on-primary); border-color: var(--primary); }}
.btn.primary:hover {{ opacity: 0.88; }}

.container {{ max-width: 1380px; margin: 0 auto; padding: 22px 24px 56px; }}
.hero-strip {{
  display: flex; align-items: flex-end; justify-content: space-between; gap: 16px;
  margin-bottom: 18px; flex-wrap: wrap;
}}
.hero-eyebrow {{
  font-size: 11.5px; color: var(--ink-faint); text-transform: uppercase; letter-spacing: 0.06em;
  font-family: "Geist Mono", ui-monospace, monospace; margin-bottom: 4px;
}}
.hero-title {{
  margin: 0; font-size: 28px; font-weight: 600; letter-spacing: -0.04em; line-height: 1.15;
}}
.kpi-grid {{
  display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 1px; margin-bottom: 20px;
  background: var(--border); border: 1px solid var(--border); border-radius: 8px; overflow: hidden;
}}
.kpi {{
  background: var(--bg-card); padding: 14px 16px;
}}
.kpi-label {{
  font-size: 11px; text-transform: uppercase; letter-spacing: 0.05em; color: var(--ink-faint);
  font-family: "Geist Mono", ui-monospace, monospace;
}}
.kpi-val {{
  font-size: 22px; font-weight: 600; letter-spacing: -0.03em; margin-top: 2px;
  font-variant-numeric: tabular-nums;
}}

.repo-cards {{
  display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 12px; margin-bottom: 20px;
}}
.repo-card {{
  background: var(--bg-card); border: 1px solid var(--border); border-radius: 8px;
  padding: 15px 16px; cursor: pointer; box-shadow: var(--shadow);
  transition: border-color 0.14s, background 0.14s;
  display: flex; flex-direction: column; justify-content: space-between; gap: 10px;
}}
.repo-card:hover {{ border-color: var(--border-strong); }}
.repo-card.active {{ border-color: var(--accent); box-shadow: 0 0 0 1px var(--accent); }}
.repo-card h3 {{
  margin: 0; font-size: 14.5px; font-weight: 600; letter-spacing: -0.02em;
  display: flex; align-items: center; justify-content: space-between; gap: 8px;
}}
.repo-desc {{ font-size: 12px; color: var(--ink-dim); margin: 4px 0 0; min-height: 36px; line-height: 1.45; }}
.repo-stats-row {{
  display: grid; grid-template-columns: repeat(4, 1fr); gap: 6px;
  border-top: 1px solid var(--border); padding-top: 10px; font-size: 11px;
}}
.repo-stats-row div b {{
  display: block; font-size: 13.5px; font-weight: 600; color: var(--ink);
  font-variant-numeric: tabular-nums;
}}
.repo-stats-row div span {{ color: var(--ink-faint); font-family: "Geist Mono", ui-monospace, monospace; font-size: 10px; }}

.explorer-shell {{
  display: grid; grid-template-columns: 1fr 370px;
  border: 1px solid var(--border); border-radius: 8px; overflow: hidden;
  background: var(--bg-elev); min-height: 540px; margin-bottom: 20px;
  box-shadow: var(--shadow);
}}
.explorer-canvas-pane {{
  position: relative; background-color: var(--bg);
  background-image: radial-gradient(var(--grid-dot) 1px, transparent 1px);
  background-size: 20px 20px;
  min-height: 540px;
}}
.explorer-header {{
  position: absolute; top: 12px; left: 12px; right: 12px;
  display: flex; align-items: center; justify-content: space-between; gap: 8px;
  pointer-events: none; z-index: 10;
}}
.toolbar-pill {{
  pointer-events: auto; background: var(--bg-elev); border: 1px solid var(--border);
  padding: 5px 9px; border-radius: 8px; box-shadow: var(--shadow);
  display: flex; align-items: center; gap: 8px;
}}
.explorer-inspector {{
  border-left: 1px solid var(--border); padding: 18px; overflow-y: auto; max-height: 600px;
  background: var(--bg-elev);
}}
svg.canvas {{ width: 100%; height: 540px; display: block; cursor: grab; }}
svg.canvas:active {{ cursor: grabbing; }}
.node-card {{ cursor: pointer; }}
.node-card rect.box {{ rx: 8; ry: 8; fill: var(--bg-card); stroke: var(--border-strong); stroke-width: 1.2; }}
.node-card:hover rect.box {{ stroke: var(--ink); stroke-width: 1.6; }}
.node-card.selected rect.box {{ stroke: var(--accent); stroke-width: 2.2; }}
.node-card.dimmed {{ opacity: 0.20; }}
.edge-path {{ fill: none; stroke: var(--border-strong); stroke-width: 1.3; opacity: 0.72; }}
.edge-path.out {{ stroke: var(--accent); stroke-width: 2.2; opacity: 1; }}
.edge-path.in {{ stroke: var(--violet); stroke-width: 2.2; opacity: 1; }}
.edge-path.dimmed {{ opacity: 0.08; }}

.section-card {{
  background: var(--bg-card); border: 1px solid var(--border);
  border-radius: 8px; padding: 18px 20px; margin-bottom: 16px;
  box-shadow: var(--shadow);
}}
.section-card h2 {{ margin: 0 0 12px; font-size: 16px; font-weight: 600; letter-spacing: -0.025em; }}
table.data-table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
table.data-table th, table.data-table td {{
  text-align: left; padding: 9px 10px; border-bottom: 1px solid var(--border); vertical-align: top;
}}
table.data-table th {{
  font-size: 11px; text-transform: uppercase; letter-spacing: 0.05em; color: var(--ink-faint);
  font-family: "Geist Mono", ui-monospace, monospace; font-weight: 500; background: var(--bg-soft);
}}
table.data-table tr:hover td {{ background: var(--bg-hover); }}
.chip {{
  display: inline-block; padding: 2px 8px; margin: 2px; border-radius: 6px;
  font-size: 11.5px; font-family: "Geist Mono", ui-monospace, monospace;
  border: 1px solid var(--border); background: var(--bg); cursor: pointer;
}}
.chip:hover {{ border-color: var(--ink); background: var(--bg-soft); }}
@media (max-width: 980px) {{
  .explorer-shell {{ grid-template-columns: 1fr; }}
  .explorer-inspector {{ border-left: none; border-top: 1px solid var(--border); }}
}}
</style>
</head>
<body>
<header class="topbar">
  <div class="brand">
    <div class="brand-mark">EL</div>
    <div class="brand-title">Explore Lab — Multi-Repo Architecture Portal</div>
    <span class="badge accent" id="repoCountBadge"></span>
    <span class="badge ok" id="generatedBadge"></span>
  </div>
  <div class="topbar-right">
    <div class="search-box">
      <input id="portalSearch" type="text" placeholder="Search across all repos & modules..." autocomplete="off">
      <span class="search-kbd">/</span>
      <div class="search-results" id="portalSearchResults"></div>
    </div>
    <button class="btn" id="themeBtn">Dark Mode</button>
  </div>
</header>

<div class="container">
  <div class="hero-strip">
    <div>
      <div class="hero-eyebrow">DISTILL-FORGE · OFFLINE CODEBASE ANATOMY</div>
      <h1 class="hero-title">Explore Lab Architecture Atlas.</h1>
    </div>
    <div style="font-size:12.5px;color:var(--ink-dim);">Zero-CDN static AST dependency graphs, test coverage maps &amp; standalone DeepWiki sites.</div>
  </div>
  <div class="kpi-grid" id="labKpis"></div>
  <div class="repo-cards" id="repoCards"></div>

  <div class="explorer-shell">
    <div class="explorer-canvas-pane">
      <div class="explorer-header">
        <div class="toolbar-pill">
          <span style="font-size:12px;font-weight:600;" id="activeRepoLabel"></span>
          <a class="btn primary" id="openFullAnatomyLink" href="#" target="_blank" rel="noopener">Open Full DeepWiki HTML</a>
        </div>
        <div class="toolbar-pill">
          <button class="btn" id="zoomInBtn">+</button>
          <button class="btn" id="zoomOutBtn">-</button>
          <button class="btn" id="fitBtn">Fit</button>
        </div>
      </div>
      <svg class="canvas" id="portalSvg" aria-label="Selected Repository Dependency Graph">
        <defs>
          <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--border-strong)"></path>
          </marker>
          <marker id="arrow-out" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--accent)"></path>
          </marker>
          <marker id="arrow-in" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--violet)"></path>
          </marker>
        </defs>
        <g id="portalViewport"></g>
      </svg>
    </div>
    <aside class="explorer-inspector" id="portalInspector"></aside>
  </div>

  <div class="section-card">
    <h2>Cross-Repository Quantitative Comparison</h2>
    <table class="data-table">
      <thead>
        <tr>
          <th>Repository</th>
          <th>Modules</th>
          <th>LOC</th>
          <th>Classes</th>
          <th>Functions</th>
          <th>Dep Edges</th>
          <th>Cycles</th>
          <th>Tests</th>
          <th>Standalone DeepWiki</th>
        </tr>
      </thead>
      <tbody id="comparisonBody"></tbody>
    </table>
  </div>
</div>

<script id="portal-data" type="application/json">{data_json}</script>
<script>
(function() {{
  const PORTAL = JSON.parse(document.getElementById("portal-data").textContent);
  const REPOS = PORTAL.repos || [];
  const LAYER_COLORS = {{
    0: "#171717", 1: "#0070f3", 2: "#7928ca", 3: "#0891b2", 4: "#29bc9b"
  }};
  const LAYER_COLORS_DARK = {{
    0: "#ededed", 1: "#3291ff", 2: "#a78bfa", 3: "#50e3c2", 4: "#f5a623"
  }};
  const LAYER_NAMES = {{
    0: "Entry / CLI", 1: "Orchestration", 2: "Core Engines", 3: "Adapters & I/O", 4: "Foundations"
  }};

  let activeRepoIdx = 0;
  let selectedMod = "";
  let viewState = {{ x: 0, y: 0, scale: 1 }};
  let panning = false, panStart = {{ x: 0, y: 0 }};

  function layerColor(idx) {{
    const isDark = document.documentElement.getAttribute("data-theme") === "blueprint";
    return (isDark ? LAYER_COLORS_DARK : LAYER_COLORS)[idx] || "#0070f3";
  }}
  function esc(s) {{
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;")
      .replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }}

  const themeBtn = document.getElementById("themeBtn");
  themeBtn.addEventListener("click", () => {{
    const cur = document.documentElement.getAttribute("data-theme");
    const nxt = cur === "paper" ? "blueprint" : "paper";
    document.documentElement.setAttribute("data-theme", nxt);
    themeBtn.textContent = nxt === "paper" ? "Dark Mode" : "Light Mode";
    renderGraph();
    renderInspector();
  }});

  document.getElementById("repoCountBadge").textContent = REPOS.length + " Repositories";
  document.getElementById("generatedBadge").textContent = PORTAL.meta.generated_at;

  const tot = PORTAL.totals;
  document.getElementById("labKpis").innerHTML = [
    ["Repositories", REPOS.length],
    ["Total Modules", tot.modules],
    ["Total LOC", tot.total_loc.toLocaleString()],
    ["Classes", tot.classes],
    ["Functions", tot.functions],
    ["Dep Edges", tot.internal_edges],
    ["Import Cycles", tot.cycles],
    ["Test Functions", tot.test_functions]
  ].map(([k, v]) => `<div class="kpi"><div class="kpi-label">${{k}}</div><div class="kpi-val">${{v}}</div></div>`).join("");

  function shortDesc(txt, maxLen) {{
    const s = String(txt || "").trim();
    if (s.length <= maxLen) return s;
    const cut = s.slice(0, maxLen - 1);
    const sp = cut.lastIndexOf(" ");
    return (sp > maxLen * 0.6 ? cut.slice(0, sp) : cut).trim() + "…";
  }}
  function renderRepoCards() {{
    document.getElementById("repoCards").innerHTML = REPOS.map((r, i) => {{
      const s = r.ir.meta.stats;
      const cycBadge = s.cycles === 0
        ? `<span class="badge ok">DAG</span>`
        : `<span class="badge warn">${{s.cycles}} cycle</span>`;
      return `
        <div class="repo-card ${{i === activeRepoIdx ? "active" : ""}}" data-repo-idx="${{i}}">
          <div>
            <h3><span class="mono">${{esc(r.name)}}</span>${{cycBadge}}</h3>
            <p class="repo-desc">${{esc(shortDesc(r.ir.meta.description, 105))}}</p>
          </div>
          <div class="repo-stats-row">
            <div><b>${{s.modules}}</b><span>MODS</span></div>
            <div><b>${{s.total_loc}}</b><span>LOC</span></div>
            <div><b>${{s.functions}}</b><span>FUNCS</span></div>
            <div><b>${{s.test_functions}}</b><span>TESTS</span></div>
          </div>
        </div>`;
    }}).join("");
    document.querySelectorAll("[data-repo-idx]").forEach(el => {{
      el.addEventListener("click", () => selectRepo(Number(el.getAttribute("data-repo-idx"))));
    }});
  }}

  function renderComparisonTable() {{
    document.getElementById("comparisonBody").innerHTML = REPOS.map((r, i) => {{
      const s = r.ir.meta.stats;
      return `
        <tr style="cursor:pointer;" data-tbl-idx="${{i}}">
          <td class="mono"><b>${{esc(r.name)}}</b></td>
          <td class="mono">${{s.modules}}</td>
          <td class="mono">${{s.total_loc}}</td>
          <td class="mono">${{s.classes}}</td>
          <td class="mono">${{s.functions}}</td>
          <td class="mono">${{s.internal_edges}}</td>
          <td class="mono">${{s.cycles}}</td>
          <td class="mono">${{s.test_functions}}</td>
          <td><a class="btn" href="${{esc(r.relative_html)}}" target="_blank" rel="noopener">Open Anatomy</a></td>
        </tr>`;
    }}).join("");
    document.querySelectorAll("[data-tbl-idx]").forEach(el => {{
      el.addEventListener("click", ev => {{
        if (ev.target.tagName === "A") return;
        selectRepo(Number(el.getAttribute("data-tbl-idx")));
      }});
    }});
  }}

  function selectRepo(idx, focusModId) {{
    activeRepoIdx = idx;
    const repo = REPOS[idx];
    const mods = repo.ir.modules;
    const ids = Object.keys(mods).sort();
    selectedMod = (focusModId && mods[focusModId])
      ? focusModId
      : (ids.find(id => mods[id].layer_index === 1) || ids[0] || "");
    document.getElementById("activeRepoLabel").textContent = repo.name + " (" + repo.ir.meta.stats.modules + " modules)";
    document.getElementById("openFullAnatomyLink").setAttribute("href", repo.relative_html);
    renderRepoCards();
    renderGraph();
    fitGraph();
    renderInspector();
  }}

  function renderGraph() {{
    const repo = REPOS[activeRepoIdx];
    const mods = repo.ir.modules;
    const ids = Object.keys(mods).sort();
    const cols = new Map();
    [0, 1, 2, 3, 4].forEach(l => cols.set(l, []));
    ids.forEach(id => cols.get(mods[id].layer_index).push(id));

    const colW = 215, colGap = 58, nodeH = 66, rowGap = 20, padX = 36, padY = 66;
    const pos = {{}};
    let colIdx = 0, maxW = 500, maxH = 380;
    const headers = [];
    [0, 1, 2, 3, 4].forEach(layer => {{
      const list = cols.get(layer);
      if (!list || !list.length) return;
      list.sort((a, b) => (mods[b].imported_by.length + mods[b].internal_imports.length) -
                          (mods[a].imported_by.length + mods[a].internal_imports.length));
      const x = padX + colIdx * (colW + colGap);
      headers.push({{ x, layer, count: list.length }});
      list.forEach((id, r) => {{
        const y = padY + r * (nodeH + rowGap);
        pos[id] = {{ x, y, w: colW, h: nodeH }};
        maxH = Math.max(maxH, y + nodeH + 50);
      }});
      maxW = Math.max(maxW, x + colW + 40);
      colIdx++;
    }});

    const sel = mods[selectedMod];
    const selOut = new Set(sel ? sel.internal_imports : []);
    const selIn = new Set(sel ? sel.imported_by : []);
    const hasSel = Boolean(selectedMod && pos[selectedMod]);

    let svg = "";
    headers.forEach(ch => {{
      const lc = layerColor(ch.layer);
      svg += `<g transform="translate(${{ch.x}}, 36)">
        <rect width="${{colW}}" height="22" rx="5" fill="var(--bg-elev)" stroke="var(--border)"></rect>
        <circle cx="11" cy="11" r="3" fill="${{lc}}"></circle>
        <text x="20" y="15" font-size="10.5" font-weight="600" fill="var(--ink)" class="mono">${{esc(LAYER_NAMES[ch.layer].toUpperCase())}} (${{ch.count}})</text>
      </g>`;
    }});

    (repo.ir.module_edges || []).forEach(e => {{
      const s = pos[e.source], t = pos[e.target];
      if (!s || !t) return;
      let cls = "edge-path", marker = "url(#arrow)";
      if (hasSel) {{
        if (e.source === selectedMod) {{ cls += " out"; marker = "url(#arrow-out)"; }}
        else if (e.target === selectedMod) {{ cls += " in"; marker = "url(#arrow-in)"; }}
        else cls += " dimmed";
      }}
      let d;
      if (s.x === t.x) {{
        const sx = s.x + s.w, sy = s.y + s.h * 0.5, tx = t.x + t.w, ty = t.y + t.h * 0.5;
        const bulge = 32 + Math.min(40, Math.abs(ty - sy) * 0.14);
        d = `M ${{sx}} ${{sy}} C ${{sx + bulge}} ${{sy}}, ${{tx + bulge}} ${{ty}}, ${{tx}} ${{ty}}`;
      }} else {{
        const fwd = s.x < t.x;
        const sx = fwd ? s.x + s.w : s.x, tx = fwd ? t.x : t.x + t.w;
        const sy = s.y + s.h * 0.5, ty = t.y + t.h * 0.5, mx = (sx + tx) * 0.5;
        d = `M ${{sx}} ${{sy}} C ${{mx}} ${{sy}}, ${{mx}} ${{ty}}, ${{tx}} ${{ty}}`;
      }}
      svg += `<path class="${{cls}}" d="${{d}}" marker-end="${{marker}}"></path>`;
    }});

    ids.forEach(id => {{
      const m = mods[id], p = pos[id];
      const shortName = id.split(".").slice(-1)[0];
      const color = layerColor(m.layer_index);
      let cls = "node-card";
      if (id === selectedMod) cls += " selected";
      else if (hasSel && !selOut.has(id) && !selIn.has(id)) cls += " dimmed";
      svg += `<g class="${{cls}}" data-mod="${{esc(id)}}" transform="translate(${{p.x}}, ${{p.y}})">
        <rect class="box" width="${{p.w}}" height="${{p.h}}"></rect>
        <rect width="4" height="${{p.h}}" rx="2" fill="${{color}}"></rect>
        <text x="12" y="22" font-size="12.5" font-weight="600" letter-spacing="-0.02em" fill="var(--ink)">${{esc(shortName)}}</text>
        <text x="12" y="39" font-size="10.5" fill="var(--ink-dim)" class="mono">${{m.loc}} LOC · CC ${{m.complexity_total}}</text>
        <text x="12" y="55" font-size="10" fill="var(--ink-faint)" class="mono">in:${{m.imported_by.length}} · out:${{m.internal_imports.length}} · tests:${{m.test_count}}</text>
      </g>`;
    }});

    const vp = document.getElementById("portalViewport");
    vp.innerHTML = svg;
    vp.dataset.w = String(maxW);
    vp.dataset.h = String(maxH);
    vp.querySelectorAll(".node-card").forEach(g => {{
      g.addEventListener("click", ev => {{
        ev.stopPropagation();
        selectedMod = g.getAttribute("data-mod");
        renderGraph();
        renderInspector();
      }});
    }});
    applyTransform();
  }}

  function renderInspector() {{
    const repo = REPOS[activeRepoIdx];
    const m = repo.ir.modules[selectedMod];
    const insp = document.getElementById("portalInspector");
    if (!m) {{ insp.innerHTML = "<p>No module selected.</p>"; return; }}
    const color = layerColor(m.layer_index);
    const deps = m.internal_imports.map(d => `<span class="chip" data-jmod="${{esc(d)}}">${{esc(d)}}</span>`).join("") || "<span style='color:var(--ink-faint);font-size:12px;'>None</span>";
    const rev = m.imported_by.map(d => `<span class="chip" data-jmod="${{esc(d)}}">${{esc(d)}}</span>`).join("") || "<span style='color:var(--ink-faint);font-size:12px;'>None</span>";
    const notes = (repo.ir.architecture_notes || []).slice(0, 3).map(n => `<li style="margin-bottom:4px;">${{esc(n)}}</li>`).join("");

    insp.innerHTML = `
      <span class="badge" style="border-color:${{color}};color:${{color}};">${{esc(m.layer)}}</span>
      <h3 class="mono" style="margin:6px 0 2px;font-size:15px;font-weight:600;word-break:break-all;">${{esc(m.module_id)}}</h3>
      <div class="mono" style="font-size:11px;color:var(--ink-faint);word-break:break-all;">${{esc(m.rel_path)}}</div>
      <p style="font-size:12.5px;color:var(--ink-dim);margin:8px 0;">${{esc(m.summary)}}</p>
      <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:1px;background:var(--border);border:1px solid var(--border);border-radius:6px;overflow:hidden;margin:10px 0;">
        <div class="kpi" style="padding:7px 4px;text-align:center;"><b style="font-size:14px;font-weight:600;">${{m.loc}}</b><div class="mono" style="font-size:10px;color:var(--ink-faint);">LOC</div></div>
        <div class="kpi" style="padding:7px 4px;text-align:center;"><b style="font-size:14px;font-weight:600;">${{m.complexity_total}}</b><div class="mono" style="font-size:10px;color:var(--ink-faint);">CC</div></div>
        <div class="kpi" style="padding:7px 4px;text-align:center;"><b style="font-size:14px;font-weight:600;">${{m.classes.length}}</b><div class="mono" style="font-size:10px;color:var(--ink-faint);">CLS</div></div>
        <div class="kpi" style="padding:7px 4px;text-align:center;"><b style="font-size:14px;font-weight:600;">${{m.functions.length}}</b><div class="mono" style="font-size:10px;color:var(--ink-faint);">FNS</div></div>
      </div>
      <div style="margin-top:12px;"><b class="mono" style="font-size:10.5px;color:var(--ink-faint);text-transform:uppercase;font-weight:500;">Imports</b><div>${{deps}}</div></div>
      <div style="margin-top:12px;"><b class="mono" style="font-size:10.5px;color:var(--ink-faint);text-transform:uppercase;font-weight:500;">Imported By</b><div>${{rev}}</div></div>
      <div style="margin-top:14px;border-top:1px solid var(--border);padding-top:12px;">
        <b class="mono" style="font-size:10.5px;color:var(--ink-faint);text-transform:uppercase;font-weight:500;">Repo Architecture Notes</b>
        <ul style="font-size:12px;color:var(--ink-dim);padding-left:16px;margin:6px 0 0;">${{notes}}</ul>
      </div>
    `;
    insp.querySelectorAll("[data-jmod]").forEach(el => {{
      el.addEventListener("click", () => {{
        selectedMod = el.getAttribute("data-jmod");
        renderGraph();
        renderInspector();
      }});
    }});
  }}

  function applyTransform() {{
    document.getElementById("portalViewport").setAttribute(
      "transform", `translate(${{viewState.x}}, ${{viewState.y}}) scale(${{viewState.scale}})`
    );
  }}
  function fitGraph() {{
    const svg = document.getElementById("portalSvg");
    const vp = document.getElementById("portalViewport");
    const rect = svg.getBoundingClientRect();
    const w = Number(vp.dataset.w || 800), h = Number(vp.dataset.h || 420);
    const scale = Math.min(1.0, Math.max(0.32, Math.min((rect.width - 28) / w, (rect.height - 28) / h)));
    viewState = {{
      scale,
      x: Math.max(12, (rect.width - w * scale) * 0.5),
      y: Math.max(12, (rect.height - h * scale) * 0.5)
    }};
    applyTransform();
  }}

  const svgEl = document.getElementById("portalSvg");
  svgEl.addEventListener("wheel", ev => {{
    ev.preventDefault();
    viewState.scale = Math.min(2.4, Math.max(0.28, viewState.scale * (ev.deltaY < 0 ? 1.12 : 0.89)));
    applyTransform();
  }}, {{ passive: false }});
  svgEl.addEventListener("mousedown", ev => {{
    panning = true;
    panStart = {{ x: ev.clientX - viewState.x, y: ev.clientY - viewState.y }};
  }});
  window.addEventListener("mousemove", ev => {{
    if (!panning) return;
    viewState.x = ev.clientX - panStart.x;
    viewState.y = ev.clientY - panStart.y;
    applyTransform();
  }});
  window.addEventListener("mouseup", () => {{ panning = false; }});
  document.getElementById("zoomInBtn").addEventListener("click", () => {{ viewState.scale = Math.min(2.4, viewState.scale * 1.18); applyTransform(); }});
  document.getElementById("zoomOutBtn").addEventListener("click", () => {{ viewState.scale = Math.max(0.28, viewState.scale * 0.84); applyTransform(); }});
  document.getElementById("fitBtn").addEventListener("click", fitGraph);

  const searchIn = document.getElementById("portalSearch");
  const searchRes = document.getElementById("portalSearchResults");
  const index = [];
  REPOS.forEach((r, rIdx) => {{
    Object.values(r.ir.modules).forEach(m => {{
      index.push({{ rIdx, modId: m.module_id, label: r.name + " :: " + m.module_id, sub: m.summary }});
    }});
  }});
  searchIn.addEventListener("input", () => {{
    const q = searchIn.value.trim().toLowerCase();
    if (!q) {{ searchRes.classList.remove("open"); return; }}
    const hits = index.filter(it => it.label.toLowerCase().includes(q) || it.sub.toLowerCase().includes(q)).slice(0, 14);
    searchRes.innerHTML = hits.length
      ? hits.map(h => `<div class="sr-item" data-ridx="${{h.rIdx}}" data-mod="${{esc(h.modId)}}"><div class="mono" style="font-weight:600;font-size:12px;">${{esc(h.label)}}</div><div style="font-size:11px;color:var(--ink-dim);">${{esc(h.sub.slice(0, 100))}}</div></div>`).join("")
      : `<div class="sr-item"><div style="font-size:11px;color:var(--ink-dim);">No matches</div></div>`;
    searchRes.classList.add("open");
    searchRes.querySelectorAll("[data-ridx]").forEach(el => {{
      el.addEventListener("click", () => {{
        searchRes.classList.remove("open");
        searchIn.value = "";
        selectRepo(Number(el.getAttribute("data-ridx")), el.getAttribute("data-mod"));
      }});
    }});
  }});
  document.addEventListener("keydown", ev => {{
    if (ev.key === "/" && document.activeElement !== searchIn) {{ ev.preventDefault(); searchIn.focus(); }}
    else if (ev.key === "Escape") {{ searchRes.classList.remove("open"); searchIn.blur(); }}
  }});
  document.addEventListener("click", ev => {{
    if (!ev.target.closest(".search-box")) searchRes.classList.remove("open");
  }});

  renderComparisonTable();
  if (REPOS.length) selectRepo(0);
}})();
</script>
</body>
</html>
"""


def build_explore_portal(
    repo_paths: Sequence[Path],
    output_portal_html: Path,
    *,
    anatomies_dir: Path | None = None,
    llm: OpenAICompatClient | None = None,
    use_llm: bool = False,
    extra_excludes: list[str] | None = None,
) -> dict[str, Any]:
    """Analyze multiple repositories read-only and generate a unified Explore Lab Portal + per-repo HTMLs."""
    excludes = DEFAULT_EXCLUDED_DIRS | frozenset(extra_excludes or ())
    sub_dir = anatomies_dir or (output_portal_html.parent / "anatomies")
    sub_dir.mkdir(parents=True, exist_ok=True)
    output_portal_html.parent.mkdir(parents=True, exist_ok=True)

    repos_payload: list[dict[str, Any]] = []
    totals = {
        "modules": 0,
        "total_loc": 0,
        "classes": 0,
        "functions": 0,
        "internal_edges": 0,
        "cycles": 0,
        "test_files": 0,
        "test_functions": 0,
    }

    for repo_path in repo_paths:
        resolved = repo_path.resolve()
        ir = RepoAnalyzer(resolved, exclude_dirs=excludes).analyze()
        ir = MultiPassSummarizer(llm=llm).enrich(ir, use_llm=use_llm)

        repo_name = ir["meta"]["repo_name"] or resolved.name
        slug = _slugify(repo_name)
        repo_html_path = sub_dir / f"{slug}-anatomy.html"
        repo_html = render_anatomy_html(ir)
        repo_html_path.write_text(repo_html, encoding="utf-8")

        try:
            rel_link = repo_html_path.relative_to(output_portal_html.parent).as_posix()
        except ValueError:
            rel_link = repo_html_path.name

        stats = ir["meta"]["stats"]
        for k in totals:
            totals[k] += int(stats.get(k, 0))

        repos_payload.append(
            {
                "name": repo_name,
                "slug": slug,
                "path": str(resolved),
                "relative_html": rel_link,
                "html_bytes": len(repo_html.encode("utf-8")),
                "ir": ir,
            }
        )

    portal_data = {
        "meta": {
            "title": "Explore Lab — Multi-Repo Architecture Portal",
            "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
            "repo_count": len(repos_payload),
        },
        "totals": totals,
        "repos": repos_payload,
    }
    portal_html = render_portal_html(portal_data)
    output_portal_html.write_text(portal_html, encoding="utf-8")

    return {
        "output_portal_html": str(output_portal_html),
        "portal_bytes": len(portal_html.encode("utf-8")),
        "repo_count": len(repos_payload),
        "totals": totals,
        "repos": [
            {
                "name": r["name"],
                "slug": r["slug"],
                "relative_html": r["relative_html"],
                "stats": r["ir"]["meta"]["stats"],
            }
            for r in repos_payload
        ],
    }
