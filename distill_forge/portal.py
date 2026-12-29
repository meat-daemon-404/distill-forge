"""Multi-Repo Explore Lab Portal Generator (Module B extension).

Runs read-only static AST + dependency/call-graph analysis across multiple
repositories, builds individual zero-CDN anatomy HTMLs for each repository, and
compiles a unified zero-CDN interactive HTML5/SVG Explore Lab Portal
(`explore-lab-portal.html`) with:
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
<html lang="en" data-theme="blueprint">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
:root, [data-theme="blueprint"] {{
  --bg: #0b0f14;
  --bg-elev: #121821;
  --bg-card: #161e29;
  --bg-hover: #1d2735;
  --border: #263244;
  --border-strong: #394b66;
  --ink: #e7edf5;
  --ink-dim: #94a3b8;
  --ink-faint: #64748b;
  --accent: #f59e0b;
  --accent-soft: rgba(245, 158, 11, 0.14);
  --cyan: #38bdf8;
  --emerald: #34d399;
  --rose: #fb7185;
  --cobalt: #60a5fa;
  --grid-dot: rgba(148, 163, 184, 0.10);
  --shadow: 0 12px 32px rgba(0, 0, 0, 0.45);
}}
[data-theme="paper"] {{
  --bg: #f6f3ec;
  --bg-elev: #fbf9f5;
  --bg-card: #ffffff;
  --bg-hover: #f1ece1;
  --border: #dcd4c4;
  --border-strong: #b9ad97;
  --ink: #1e242b;
  --ink-dim: #525d6a;
  --ink-faint: #7c8794;
  --accent: #c2410c;
  --accent-soft: rgba(194, 65, 12, 0.10);
  --cyan: #0369a1;
  --emerald: #047857;
  --rose: #be123c;
  --cobalt: #1d4ed8;
  --grid-dot: rgba(30, 36, 43, 0.08);
  --shadow: 0 8px 24px rgba(30, 36, 43, 0.09);
}}
* {{ box-sizing: border-box; }}
html, body {{
  margin: 0; padding: 0; min-height: 100%;
  background: var(--bg); color: var(--ink);
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Inter", system-ui, sans-serif;
  font-size: 14px; line-height: 1.5;
}}
code, .mono {{
  font-family: ui-monospace, "Cascadia Code", "JetBrains Mono", Consolas, Menlo, monospace;
}}
header.topbar {{
  position: sticky; top: 0; z-index: 30;
  display: flex; align-items: center; justify-content: space-between; gap: 14px;
  padding: 10px 22px; background: var(--bg-elev); border-bottom: 1px solid var(--border);
}}
.brand {{ display: flex; align-items: center; gap: 10px; }}
.brand-mark {{
  width: 30px; height: 30px; border-radius: 7px;
  background: var(--accent-soft); border: 1px solid var(--accent);
  display: grid; place-items: center; color: var(--accent); font-weight: 800; font-size: 13px;
}}
.brand-title {{ font-weight: 800; font-size: 15.5px; letter-spacing: -0.01em; }}
.badge {{
  display: inline-flex; align-items: center; gap: 4px;
  padding: 2px 8px; border-radius: 999px; font-size: 11px; font-weight: 600;
  border: 1px solid var(--border); background: var(--bg-card); color: var(--ink-dim);
  white-space: nowrap;
}}
.badge.ok {{ border-color: var(--emerald); color: var(--emerald); }}
.badge.warn {{ border-color: var(--rose); color: var(--rose); }}
.badge.accent {{ border-color: var(--accent); color: var(--accent); background: var(--accent-soft); }}
.topbar-right {{ display: flex; align-items: center; gap: 10px; }}
.search-box {{ position: relative; }}
.search-box input {{
  width: 260px; padding: 6px 28px 6px 10px; border-radius: 6px;
  border: 1px solid var(--border); background: var(--bg); color: var(--ink); font-size: 12.5px; outline: none;
}}
.search-box input:focus {{ border-color: var(--accent); }}
.search-kbd {{
  position: absolute; right: 8px; top: 6px; font-size: 10px; color: var(--ink-faint);
  border: 1px solid var(--border); padding: 0 4px; border-radius: 3px;
}}
.search-results {{
  position: absolute; top: 36px; right: 0; width: 420px; max-height: 380px; overflow-y: auto;
  background: var(--bg-elev); border: 1px solid var(--border-strong); border-radius: 8px;
  box-shadow: var(--shadow); display: none; z-index: 50;
}}
.search-results.open {{ display: block; }}
.sr-item {{ padding: 8px 12px; border-bottom: 1px solid var(--border); cursor: pointer; }}
.sr-item:hover {{ background: var(--bg-hover); }}
.btn {{
  padding: 5px 11px; border-radius: 6px; border: 1px solid var(--border);
  background: var(--bg-card); color: var(--ink); cursor: pointer;
  font-size: 12px; font-weight: 600; text-decoration: none; display: inline-flex; align-items: center; gap: 5px;
}}
.btn:hover {{ background: var(--bg-hover); border-color: var(--border-strong); }}
.btn.primary {{ background: var(--accent); color: #0b0f14; border-color: var(--accent); }}
[data-theme="paper"] .btn.primary {{ color: #ffffff; }}

.container {{ max-width: 1380px; margin: 0 auto; padding: 20px 22px 48px; }}
.kpi-grid {{
  display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 10px; margin-bottom: 18px;
}}
.kpi {{
  background: var(--bg-card); border: 1px solid var(--border);
  border-radius: 8px; padding: 12px 14px;
}}
.kpi-label {{ font-size: 11px; text-transform: uppercase; letter-spacing: 0.06em; color: var(--ink-faint); }}
.kpi-val {{ font-size: 22px; font-weight: 800; margin-top: 2px; font-variant-numeric: tabular-nums; }}

.repo-cards {{
  display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 12px; margin-bottom: 20px;
}}
.repo-card {{
  background: var(--bg-card); border: 1px solid var(--border); border-radius: 10px;
  padding: 14px 16px; cursor: pointer; transition: border-color 0.15s, transform 0.12s;
  display: flex; flex-direction: column; justify-content: space-between; gap: 10px;
}}
.repo-card:hover {{ border-color: var(--border-strong); transform: translateY(-1px); }}
.repo-card.active {{ border-color: var(--accent); box-shadow: 0 0 0 1px var(--accent); }}
.repo-card h3 {{ margin: 0; font-size: 15px; display: flex; align-items: center; justify-content: space-between; gap: 8px; }}
.repo-desc {{ font-size: 12px; color: var(--ink-dim); margin: 4px 0 0; min-height: 36px; }}
.repo-stats-row {{
  display: grid; grid-template-columns: repeat(4, 1fr); gap: 6px;
  border-top: 1px solid var(--border); padding-top: 8px; font-size: 11px;
}}
.repo-stats-row div b {{ display: block; font-size: 13px; color: var(--ink); }}
.repo-stats-row div span {{ color: var(--ink-faint); }}

.explorer-shell {{
  display: grid; grid-template-columns: 1fr 360px;
  border: 1px solid var(--border); border-radius: 10px; overflow: hidden;
  background: var(--bg-elev); min-height: 540px; margin-bottom: 20px;
}}
.explorer-canvas-pane {{
  position: relative;
  background-image: radial-gradient(var(--grid-dot) 1px, transparent 1px);
  background-size: 20px 20px;
  min-height: 540px;
}}
.explorer-header {{
  position: absolute; top: 10px; left: 12px; right: 12px;
  display: flex; align-items: center; justify-content: space-between; gap: 8px;
  pointer-events: none; z-index: 10;
}}
.toolbar-pill {{
  pointer-events: auto; background: var(--bg-elev); border: 1px solid var(--border);
  padding: 6px 10px; border-radius: 8px; box-shadow: var(--shadow);
  display: flex; align-items: center; gap: 8px;
}}
.explorer-inspector {{
  border-left: 1px solid var(--border); padding: 16px; overflow-y: auto; max-height: 600px;
}}
svg.canvas {{ width: 100%; height: 540px; display: block; cursor: grab; }}
svg.canvas:active {{ cursor: grabbing; }}
.node-card {{ cursor: pointer; }}
.node-card rect.box {{ rx: 7; ry: 7; fill: var(--bg-card); stroke: var(--border-strong); stroke-width: 1.5; }}
.node-card.selected rect.box {{ stroke: var(--accent); stroke-width: 2.5; }}
.node-card.dimmed {{ opacity: 0.22; }}
.edge-path {{ fill: none; stroke: var(--border-strong); stroke-width: 1.4; opacity: 0.6; }}
.edge-path.out {{ stroke: var(--cyan); stroke-width: 2.2; opacity: 1; }}
.edge-path.in {{ stroke: var(--accent); stroke-width: 2.2; opacity: 1; }}
.edge-path.dimmed {{ opacity: 0.08; }}

.section-card {{
  background: var(--bg-card); border: 1px solid var(--border);
  border-radius: 10px; padding: 16px 18px; margin-bottom: 16px;
}}
.section-card h2 {{ margin: 0 0 10px; font-size: 15px; }}
table.data-table {{ width: 100%; border-collapse: collapse; font-size: 12.5px; }}
table.data-table th, table.data-table td {{
  text-align: left; padding: 8px 10px; border-bottom: 1px solid var(--border); vertical-align: top;
}}
table.data-table th {{ font-size: 11px; text-transform: uppercase; letter-spacing: 0.05em; color: var(--ink-faint); }}
table.data-table tr:hover td {{ background: var(--bg-hover); }}
.chip {{
  display: inline-block; padding: 2px 7px; margin: 2px; border-radius: 5px;
  font-size: 11px; border: 1px solid var(--border); background: var(--bg-card); cursor: pointer;
}}
.chip:hover {{ border-color: var(--accent); color: var(--accent); }}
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
    <button class="btn" id="themeBtn">Theme</button>
  </div>
</header>

<div class="container">
  <div class="kpi-grid" id="labKpis"></div>
  <div class="repo-cards" id="repoCards"></div>

  <div class="explorer-shell">
    <div class="explorer-canvas-pane">
      <div class="explorer-header">
        <div class="toolbar-pill">
          <span style="font-size:12px;font-weight:700;" id="activeRepoLabel"></span>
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
            <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--cyan)"></path>
          </marker>
          <marker id="arrow-in" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--accent)"></path>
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
    0: "#f59e0b", 1: "#38bdf8", 2: "#60a5fa", 3: "#a78bfa", 4: "#34d399"
  }};
  const LAYER_NAMES = {{
    0: "Entry / CLI", 1: "Orchestration", 2: "Core Engines", 3: "Adapters & I/O", 4: "Foundations"
  }};

  let activeRepoIdx = 0;
  let selectedMod = "";
  let viewState = {{ x: 0, y: 0, scale: 1 }};
  let panning = false, panStart = {{ x: 0, y: 0 }};

  function esc(s) {{
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;")
      .replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }}

  document.getElementById("themeBtn").addEventListener("click", () => {{
    const cur = document.documentElement.getAttribute("data-theme");
    document.documentElement.setAttribute("data-theme", cur === "blueprint" ? "paper" : "blueprint");
  }});

  document.getElementById("repoCountBadge").textContent = REPOS.length + " Repositories";
  document.getElementById("generatedBadge").textContent = PORTAL.meta.generated_at;

  // Lab-wide KPIs
  const tot = PORTAL.totals;
  document.getElementById("labKpis").innerHTML = [
    ["Repositories", REPOS.length],
    ["Total Modules", tot.modules],
    ["Total LOC", tot.total_loc.toLocaleString()],
    ["Classes", tot.classes],
    ["Functions / Methods", tot.functions],
    ["Dependency Edges", tot.internal_edges],
    ["Import Cycles", tot.cycles],
    ["Test Functions", tot.test_functions]
  ].map(([k, v]) => `<div class="kpi"><div class="kpi-label">${{k}}</div><div class="kpi-val">${{v}}</div></div>`).join("");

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
            <p class="repo-desc">${{esc((r.ir.meta.description || "").slice(0, 110))}}</p>
          </div>
          <div class="repo-stats-row">
            <div><b>${{s.modules}}</b><span>Mods</span></div>
            <div><b>${{s.total_loc}}</b><span>LOC</span></div>
            <div><b>${{s.functions}}</b><span>Funcs</span></div>
            <div><b>${{s.test_functions}}</b><span>Tests</span></div>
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
      svg += `<g transform="translate(${{ch.x}}, 36)">
        <rect width="${{colW}}" height="22" rx="4" fill="var(--bg-elev)" stroke="${{LAYER_COLORS[ch.layer]}}" stroke-opacity="0.6"></rect>
        <text x="8" y="15" font-size="10.5" font-weight="700" fill="${{LAYER_COLORS[ch.layer]}}">${{esc(LAYER_NAMES[ch.layer])}} (${{ch.count}})</text>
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
      const color = LAYER_COLORS[m.layer_index] || "#60a5fa";
      let cls = "node-card";
      if (id === selectedMod) cls += " selected";
      else if (hasSel && !selOut.has(id) && !selIn.has(id)) cls += " dimmed";
      svg += `<g class="${{cls}}" data-mod="${{esc(id)}}" transform="translate(${{p.x}}, ${{p.y}})">
        <rect class="box" width="${{p.w}}" height="${{p.h}}"></rect>
        <rect width="5" height="${{p.h}}" rx="2" fill="${{color}}"></rect>
        <text x="12" y="22" font-size="12.5" font-weight="700" fill="var(--ink)">${{esc(shortName)}}</text>
        <text x="12" y="38" font-size="10.5" fill="var(--ink-dim)" class="mono">${{m.loc}} LOC · CC ${{m.complexity_total}}</text>
        <text x="12" y="54" font-size="10" fill="var(--ink-faint)">in:${{m.imported_by.length}} · out:${{m.internal_imports.length}} · tests:${{m.test_count}}</text>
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
    const color = LAYER_COLORS[m.layer_index] || "#60a5fa";
    const deps = m.internal_imports.map(d => `<span class="chip" data-jmod="${{esc(d)}}">${{esc(d)}}</span>`).join("") || "<span style='color:var(--ink-faint);font-size:12px;'>None</span>";
    const rev = m.imported_by.map(d => `<span class="chip" data-jmod="${{esc(d)}}">${{esc(d)}}</span>`).join("") || "<span style='color:var(--ink-faint);font-size:12px;'>None</span>";
    const notes = (repo.ir.architecture_notes || []).slice(0, 3).map(n => `<li style="margin-bottom:4px;">${{esc(n)}}</li>`).join("");

    insp.innerHTML = `
      <span class="badge" style="border-color:${{color}};color:${{color}};">${{esc(m.layer)}}</span>
      <h3 class="mono" style="margin:6px 0 2px;font-size:15px;word-break:break-all;">${{esc(m.module_id)}}</h3>
      <div style="font-size:11px;color:var(--ink-faint);word-break:break-all;">${{esc(m.rel_path)}}</div>
      <p style="font-size:12.5px;color:var(--ink-dim);margin:8px 0;">${{esc(m.summary)}}</p>
      <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin:10px 0;">
        <div class="kpi" style="padding:6px;text-align:center;"><b style="font-size:13px;">${{m.loc}}</b><div style="font-size:10px;color:var(--ink-faint);">LOC</div></div>
        <div class="kpi" style="padding:6px;text-align:center;"><b style="font-size:13px;">${{m.complexity_total}}</b><div style="font-size:10px;color:var(--ink-faint);">CC</div></div>
        <div class="kpi" style="padding:6px;text-align:center;"><b style="font-size:13px;">${{m.classes.length}}</b><div style="font-size:10px;color:var(--ink-faint);">Classes</div></div>
        <div class="kpi" style="padding:6px;text-align:center;"><b style="font-size:13px;">${{m.functions.length}}</b><div style="font-size:10px;color:var(--ink-faint);">Funcs</div></div>
      </div>
      <div style="margin-top:10px;"><b style="font-size:11px;color:var(--ink-faint);text-transform:uppercase;">Imports</b><div>${{deps}}</div></div>
      <div style="margin-top:10px;"><b style="font-size:11px;color:var(--ink-faint);text-transform:uppercase;">Imported By</b><div>${{rev}}</div></div>
      <div style="margin-top:14px;border-top:1px solid var(--border);padding-top:10px;">
        <b style="font-size:11px;color:var(--ink-faint);text-transform:uppercase;">Repo Architecture Notes</b>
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
    const scale = Math.min(1.0, Math.max(0.32, Math.min((rect.width - 24) / w, (rect.height - 24) / h)));
    viewState = {{
      scale,
      x: Math.max(10, (rect.width - w * scale) * 0.5),
      y: Math.max(10, (rect.height - h * scale) * 0.5)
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

  // Cross-repo search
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
      ? hits.map(h => `<div class="sr-item" data-ridx="${{h.rIdx}}" data-mod="${{esc(h.modId)}}"><div class="mono" style="font-weight:700;font-size:12px;">${{esc(h.label)}}</div><div style="font-size:11px;color:var(--ink-dim);">${{esc(h.sub.slice(0, 100))}}</div></div>`).join("")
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
