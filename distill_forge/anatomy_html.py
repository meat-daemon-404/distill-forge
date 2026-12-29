"""Zero-CDN Self-Contained Interactive HTML5/SVG Codebase Anatomy Renderer.

Renders a complete offline DeepWiki & Architecture Explorer site with:
- Blueprint Dark / Daylight Paper theme toggle
- Interactive Pan/Zoom SVG Module Dependency Graph (layered topological layout,
  click-to-highlight upstream/downstream neighborhoods, layer filter pills, Mermaid export)
- Interactive Symbol Call-Graph Explorer (Callers -> Focus Symbol -> Callees SVG)
- Execution Flow Walkthroughs & Guided Onboarding Reading Order
- Inline SVG Complexity, LOC, Fan-In/Fan-Out & Test Coverage Charts
- Searchable Domain Glossary & Global `/` Fuzzy Symbol Search
- Strictly zero external CDN scripts, stylesheets, or font links.
"""

from __future__ import annotations

import html
import json
from typing import Any


def _safe_json_for_script(obj: Any) -> str:
    """Serialize JSON safely for inline <script> embedding."""
    raw = json.dumps(obj, ensure_ascii=False)
    return raw.replace("<", "\\u003c").replace(">", "\\u003e")


def render_anatomy_html(ir: dict[str, Any]) -> str:
    meta = ir["meta"]
    title = f"{meta['repo_name']} — Codebase Anatomy & DeepWiki"
    escaped_title = html.escape(title)
    data_json = _safe_json_for_script(ir)

    return f"""<!DOCTYPE html>
<html lang="en" data-theme="blueprint">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escaped_title}</title>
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
  --sand: #eab308;
  --grid-dot: rgba(148, 163, 184, 0.11);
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
  --sand: #a16207;
  --grid-dot: rgba(30, 36, 43, 0.08);
  --shadow: 0 8px 24px rgba(30, 36, 43, 0.09);
}}
* {{ box-sizing: border-box; }}
html, body {{
  margin: 0; padding: 0; height: 100%;
  background: var(--bg); color: var(--ink);
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Inter", system-ui, sans-serif;
  font-size: 14px; line-height: 1.5;
  -webkit-font-smoothing: antialiased;
}}
code, pre, .mono {{
  font-family: ui-monospace, "Cascadia Code", "JetBrains Mono", Consolas, Menlo, monospace;
}}
.app-shell {{
  display: grid;
  grid-template-rows: 56px 1fr;
  height: 100vh;
  overflow: hidden;
}}
header.topbar {{
  display: flex; align-items: center; justify-content: space-between;
  padding: 0 18px; gap: 14px;
  background: var(--bg-elev);
  border-bottom: 1px solid var(--border);
  z-index: 20;
}}
.brand {{
  display: flex; align-items: center; gap: 10px; min-width: 0;
}}
.brand-mark {{
  width: 28px; height: 28px; border-radius: 6px;
  background: var(--accent-soft); border: 1px solid var(--accent);
  display: grid; place-items: center; color: var(--accent);
  font-weight: 800; font-size: 13px; flex-shrink: 0;
}}
.brand-title {{
  font-weight: 700; font-size: 15px; letter-spacing: -0.01em;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}}
.badge {{
  display: inline-flex; align-items: center; gap: 4px;
  padding: 2px 8px; border-radius: 999px; font-size: 11px; font-weight: 600;
  border: 1px solid var(--border); background: var(--bg-card); color: var(--ink-dim);
  white-space: nowrap;
}}
.badge.ok {{ border-color: var(--emerald); color: var(--emerald); }}
.badge.warn {{ border-color: var(--rose); color: var(--rose); }}
.badge.accent {{ border-color: var(--accent); color: var(--accent); background: var(--accent-soft); }}
nav.tabs {{
  display: flex; gap: 4px; background: var(--bg);
  padding: 4px; border-radius: 8px; border: 1px solid var(--border);
}}
nav.tabs button {{
  border: none; background: transparent; color: var(--ink-dim);
  padding: 5px 12px; border-radius: 6px; cursor: pointer;
  font-size: 12.5px; font-weight: 600; transition: background 0.15s, color 0.15s;
}}
nav.tabs button:hover {{ color: var(--ink); background: var(--bg-hover); }}
nav.tabs button.active {{ background: var(--accent); color: #0b0f14; }}
[data-theme="paper"] nav.tabs button.active {{ color: #ffffff; }}
.topbar-right {{
  display: flex; align-items: center; gap: 8px;
}}
.search-box {{
  position: relative; display: flex; align-items: center;
}}
.search-box input {{
  width: 220px; padding: 6px 28px 6px 10px;
  border-radius: 6px; border: 1px solid var(--border);
  background: var(--bg); color: var(--ink); font-size: 12.5px;
  outline: none;
}}
.search-box input:focus {{ border-color: var(--accent); }}
.search-kbd {{
  position: absolute; right: 7px; font-size: 10px; color: var(--ink-faint);
  border: 1px solid var(--border); padding: 0 4px; border-radius: 3px;
}}
.btn {{
  padding: 5px 10px; border-radius: 6px; border: 1px solid var(--border);
  background: var(--bg-card); color: var(--ink); cursor: pointer;
  font-size: 12px; font-weight: 600; display: inline-flex; align-items: center; gap: 5px;
}}
.btn:hover {{ background: var(--bg-hover); border-color: var(--border-strong); }}
.workspace {{
  display: grid;
  grid-template-columns: 1fr 370px;
  min-height: 0;
  overflow: hidden;
}}
.main-pane {{
  position: relative; overflow: auto; min-height: 0;
}}
.inspector {{
  border-left: 1px solid var(--border);
  background: var(--bg-elev);
  overflow-y: auto; padding: 16px;
}}
.view {{ display: none; height: 100%; }}
.view.active {{ display: block; }}

/* Graph Canvas */
.graph-wrap {{
  position: relative; width: 100%; height: 100%; overflow: hidden;
  background-image: radial-gradient(var(--grid-dot) 1px, transparent 1px);
  background-size: 20px 20px;
}}
.graph-toolbar {{
  position: absolute; top: 12px; left: 12px; right: 12px;
  display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
  gap: 8px; pointer-events: none; z-index: 10;
}}
.toolbar-group {{
  display: flex; flex-wrap: wrap; gap: 6px; pointer-events: auto;
  background: var(--bg-elev); border: 1px solid var(--border);
  padding: 5px 8px; border-radius: 8px; box-shadow: var(--shadow);
}}
.pill {{
  border: 1px solid var(--border); background: var(--bg-card); color: var(--ink-dim);
  padding: 3px 9px; border-radius: 999px; font-size: 11.5px; font-weight: 600;
  cursor: pointer; display: inline-flex; align-items: center; gap: 5px;
}}
.pill .dot {{ width: 8px; height: 8px; border-radius: 50%; }}
.pill.active {{ border-color: var(--accent); color: var(--ink); background: var(--accent-soft); }}
svg.canvas {{ width: 100%; height: 100%; cursor: grab; display: block; }}
svg.canvas:active {{ cursor: grabbing; }}
.node-card {{ cursor: pointer; transition: opacity 0.15s; }}
.node-card rect.box {{
  rx: 8; ry: 8; fill: var(--bg-card); stroke: var(--border-strong); stroke-width: 1.5;
}}
.node-card:hover rect.box {{ stroke: var(--accent); stroke-width: 2; }}
.node-card.selected rect.box {{ stroke: var(--accent); stroke-width: 2.6; }}
.node-card.dimmed {{ opacity: 0.22; }}
.edge-path {{
  fill: none; stroke: var(--border-strong); stroke-width: 1.5; opacity: 0.65;
  transition: opacity 0.15s, stroke 0.15s, stroke-width 0.15s;
}}
.edge-path.out {{ stroke: var(--cyan); stroke-width: 2.4; opacity: 1; }}
.edge-path.in {{ stroke: var(--accent); stroke-width: 2.4; opacity: 1; }}
.edge-path.dimmed {{ opacity: 0.08; }}

/* Content Pages */
.page-pad {{ padding: 20px 24px 48px; max-width: 1120px; }}
.kpi-grid {{
  display: grid; grid-template-columns: repeat(auto-fit, minmax(145px, 1fr));
  gap: 10px; margin-bottom: 18px;
}}
.kpi {{
  background: var(--bg-card); border: 1px solid var(--border);
  border-radius: 8px; padding: 12px 14px;
}}
.kpi-label {{ font-size: 11px; text-transform: uppercase; letter-spacing: 0.06em; color: var(--ink-faint); }}
.kpi-val {{ font-size: 22px; font-weight: 800; margin-top: 2px; font-variant-numeric: tabular-nums; }}
.section-card {{
  background: var(--bg-card); border: 1px solid var(--border);
  border-radius: 10px; padding: 16px 18px; margin-bottom: 16px;
}}
.section-card h2 {{
  margin: 0 0 10px; font-size: 15px; display: flex; align-items: center; gap: 8px;
}}
.flow-steps {{
  display: flex; flex-wrap: wrap; gap: 8px; align-items: stretch; margin-top: 10px;
}}
.flow-step {{
  flex: 1 1 200px; max-width: 270px;
  border: 1px solid var(--border); border-radius: 8px; padding: 10px 12px;
  background: var(--bg-elev); cursor: pointer; transition: border-color 0.15s;
}}
.flow-step:hover {{ border-color: var(--accent); }}
.flow-step .step-num {{
  font-size: 10.5px; font-weight: 700; color: var(--accent); text-transform: uppercase;
}}
.flow-step .step-sym {{ font-weight: 700; font-size: 12.5px; margin: 2px 0; word-break: break-all; }}
.flow-step .step-doc {{ font-size: 11.5px; color: var(--ink-dim); }}

/* Inspector */
.insp-header {{ border-bottom: 1px solid var(--border); padding-bottom: 12px; margin-bottom: 12px; }}
.insp-title {{ font-size: 16px; font-weight: 800; word-break: break-all; margin: 4px 0; }}
.insp-path {{ font-size: 11.5px; color: var(--ink-faint); word-break: break-all; }}
.insp-metrics {{
  display: grid; grid-template-columns: repeat(4, 1fr); gap: 6px; margin: 10px 0;
}}
.insp-m {{
  background: var(--bg-card); border: 1px solid var(--border);
  border-radius: 6px; padding: 6px; text-align: center;
}}
.insp-m b {{ display: block; font-size: 14px; }}
.insp-m span {{ font-size: 10px; color: var(--ink-faint); text-transform: uppercase; }}
.insp-sec {{ margin-top: 14px; }}
.insp-sec h3 {{
  font-size: 11.5px; text-transform: uppercase; letter-spacing: 0.06em;
  color: var(--ink-faint); margin: 0 0 6px;
}}
.chip-list {{ display: flex; flex-wrap: wrap; gap: 5px; }}
.chip {{
  padding: 3px 8px; border-radius: 5px; font-size: 11.5px;
  border: 1px solid var(--border); background: var(--bg-card); color: var(--ink);
  cursor: pointer;
}}
.chip:hover {{ border-color: var(--accent); color: var(--accent); }}
.chip.ext {{ cursor: default; color: var(--ink-dim); }}
.sym-item {{
  padding: 7px 9px; border-radius: 6px; border: 1px solid var(--border);
  background: var(--bg-card); margin-bottom: 6px; cursor: pointer;
}}
.sym-item:hover {{ border-color: var(--cyan); }}
.sym-sig {{ font-size: 11px; color: var(--ink-dim); word-break: break-all; margin-top: 2px; }}

/* Tables */
table.data-table {{ width: 100%; border-collapse: collapse; font-size: 12.5px; }}
table.data-table th, table.data-table td {{
  text-align: left; padding: 8px 10px; border-bottom: 1px solid var(--border);
  vertical-align: top;
}}
table.data-table th {{
  font-size: 11px; text-transform: uppercase; letter-spacing: 0.05em; color: var(--ink-faint);
}}
table.data-table tr:hover td {{ background: var(--bg-hover); }}

/* Search Dropdown */
.search-results {{
  position: absolute; top: 36px; right: 0; width: 390px; max-height: 400px;
  overflow-y: auto; background: var(--bg-elev); border: 1px solid var(--border-strong);
  border-radius: 8px; box-shadow: var(--shadow); display: none; z-index: 40;
}}
.search-results.open {{ display: block; }}
.sr-item {{
  padding: 8px 12px; border-bottom: 1px solid var(--border); cursor: pointer;
}}
.sr-item:hover {{ background: var(--bg-hover); }}
.sr-name {{ font-weight: 700; font-size: 12.5px; }}
.sr-meta {{ font-size: 11px; color: var(--ink-dim); }}

/* Call graph controls */
.call-controls {{
  display: flex; gap: 10px; align-items: center; padding: 12px 18px;
  border-bottom: 1px solid var(--border); background: var(--bg-elev);
}}
.call-controls select {{
  background: var(--bg-card); color: var(--ink); border: 1px solid var(--border);
  border-radius: 6px; padding: 6px 10px; font-size: 12.5px; max-width: 420px;
}}
.toast {{
  position: fixed; bottom: 18px; left: 50%; transform: translateX(-50%);
  background: var(--accent); color: #0b0f14; font-weight: 700; font-size: 12.5px;
  padding: 7px 14px; border-radius: 6px; box-shadow: var(--shadow);
  opacity: 0; pointer-events: none; transition: opacity 0.2s; z-index: 50;
}}
.toast.show {{ opacity: 1; }}
@media (max-width: 960px) {{
  .workspace {{ grid-template-columns: 1fr; grid-template-rows: 1fr 300px; }}
  .inspector {{ border-left: none; border-top: 1px solid var(--border); }}
}}
</style>
</head>
<body>
<div class="app-shell">
  <header class="topbar">
    <div class="brand">
      <div class="brand-mark">DF</div>
      <div class="brand-title" id="repoTitle"></div>
      <span class="badge" id="versionBadge"></span>
      <span class="badge ok" id="cycleBadge"></span>
    </div>
    <nav class="tabs" role="tablist">
      <button class="active" data-tab="graph">Architecture Graph</button>
      <button data-tab="calls">Call Graph</button>
      <button data-tab="wiki">DeepWiki &amp; Flows</button>
      <button data-tab="metrics">Metrics &amp; Hotspots</button>
      <button data-tab="glossary">Glossary</button>
    </nav>
    <div class="topbar-right">
      <div class="search-box">
        <input id="globalSearch" type="text" placeholder="Search modules, symbols..." autocomplete="off">
        <span class="search-kbd">/</span>
        <div class="search-results" id="searchResults"></div>
      </div>
      <button class="btn" id="themeBtn" title="Toggle Blueprint / Paper theme">Theme</button>
    </div>
  </header>

  <div class="workspace">
    <main class="main-pane">
      <!-- TAB 1: ARCHITECTURE GRAPH -->
      <section class="view active" id="view-graph">
        <div class="graph-wrap">
          <div class="graph-toolbar">
            <div class="toolbar-group" id="layerFilters"></div>
            <div class="toolbar-group">
              <button class="btn" id="zoomInBtn">+</button>
              <button class="btn" id="zoomOutBtn">-</button>
              <button class="btn" id="fitGraphBtn">Fit</button>
              <button class="btn" id="copyMermaidBtn">Copy Mermaid</button>
            </div>
          </div>
          <svg class="canvas" id="archSvg" aria-label="Module Dependency Graph">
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
            <g id="archViewport"></g>
          </svg>
        </div>
      </section>

      <!-- TAB 2: CALL GRAPH -->
      <section class="view" id="view-calls">
        <div style="display:flex;flex-direction:column;height:100%;">
          <div class="call-controls">
            <label for="symSelect" style="font-weight:700;font-size:12px;color:var(--ink-dim);">Focused Symbol:</label>
            <select id="symSelect"></select>
            <span class="badge" id="callStatsBadge"></span>
          </div>
          <div class="graph-wrap" style="flex:1;">
            <svg class="canvas" id="callSvg" aria-label="Symbol Call Graph">
              <defs>
                <marker id="carrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                  <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--cyan)"></path>
                </marker>
              </defs>
              <g id="callViewport"></g>
            </svg>
          </div>
        </div>
      </section>

      <!-- TAB 3: DEEPWIKI & FLOWS -->
      <section class="view" id="view-wiki">
        <div class="page-pad" id="wikiContent"></div>
      </section>

      <!-- TAB 4: METRICS -->
      <section class="view" id="view-metrics">
        <div class="page-pad" id="metricsContent"></div>
      </section>

      <!-- TAB 5: GLOSSARY -->
      <section class="view" id="view-glossary">
        <div class="page-pad" id="glossaryContent"></div>
      </section>
    </main>

    <aside class="inspector" id="inspector"></aside>
  </div>
</div>
<div class="toast" id="toast"></div>

<script id="anatomy-data" type="application/json">{data_json}</script>
<script>
(function() {{
  const DATA = JSON.parse(document.getElementById("anatomy-data").textContent);
  const MODULES = DATA.modules;
  const MOD_IDS = Object.keys(MODULES).sort();
  const SYMBOLS = DATA.call_graph.symbols || {{}};
  const CALL_EDGES = DATA.call_graph.edges || [];

  const LAYER_COLORS = {{
    0: "#f59e0b", // Entry / CLI
    1: "#38bdf8", // Orchestration
    2: "#60a5fa", // Core Engines
    3: "#a78bfa", // Adapters & I/O
    4: "#34d399"  // Foundations
  }};
  const LAYER_NAMES = {{
    0: "Entry / CLI",
    1: "Orchestration",
    2: "Core Engines",
    3: "Adapters & I/O",
    4: "Foundations"
  }};

  let selectedMod = MOD_IDS.find(id => MODULES[id].layer_index === 1) || MOD_IDS[0] || "";
  let activeLayers = new Set([0, 1, 2, 3, 4]);
  let viewBoxState = {{ x: 0, y: 0, scale: 1 }};
  let isPanning = false, panStart = {{ x: 0, y: 0 }};

  function esc(s) {{
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;")
      .replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }}
  function toast(msg) {{
    const el = document.getElementById("toast");
    el.textContent = msg;
    el.classList.add("show");
    setTimeout(() => el.classList.remove("show"), 1900);
  }}

  // Header metadata
  document.getElementById("repoTitle").textContent = DATA.meta.repo_name + " — Anatomy";
  document.getElementById("versionBadge").textContent =
    (DATA.meta.version ? "v" + DATA.meta.version + " · " : "") + DATA.meta.enrichment_mode;
  const cycBadge = document.getElementById("cycleBadge");
  if (DATA.cycles.length === 0) {{
    cycBadge.textContent = "0 Import Cycles (DAG)";
    cycBadge.className = "badge ok";
  }} else {{
    cycBadge.textContent = DATA.cycles.length + " Cycle(s)";
    cycBadge.className = "badge warn";
  }}

  // Theme toggle
  document.getElementById("themeBtn").addEventListener("click", () => {{
    const cur = document.documentElement.getAttribute("data-theme");
    document.documentElement.setAttribute("data-theme", cur === "blueprint" ? "paper" : "blueprint");
  }});

  // Tab switching
  document.querySelectorAll("nav.tabs button").forEach(btn => {{
    btn.addEventListener("click", () => {{
      const tab = btn.getAttribute("data-tab");
      document.querySelectorAll("nav.tabs button").forEach(b => b.classList.toggle("active", b === btn));
      document.querySelectorAll(".view").forEach(v => v.classList.toggle("active", v.id === "view-" + tab));
    }});
  }});

  function switchTab(tab) {{
    document.querySelectorAll("nav.tabs button").forEach(b => {{
      b.classList.toggle("active", b.getAttribute("data-tab") === tab);
    }});
    document.querySelectorAll(".view").forEach(v => v.classList.toggle("active", v.id === "view-" + tab));
  }}

  // Layer Filter Pills
  function renderLayerFilters() {{
    const box = document.getElementById("layerFilters");
    const present = new Set(MOD_IDS.map(id => MODULES[id].layer_index));
    let html = "";
    [0, 1, 2, 3, 4].forEach(idx => {{
      if (!present.has(idx)) return;
      const active = activeLayers.has(idx) ? "active" : "";
      html += `<button class="pill ${{active}}" data-layer="${{idx}}"><span class="dot" style="background:${{LAYER_COLORS[idx]}}"></span>${{LAYER_NAMES[idx]}}</button>`;
    }});
    box.innerHTML = html;
    box.querySelectorAll(".pill").forEach(p => {{
      p.addEventListener("click", () => {{
        const l = Number(p.getAttribute("data-layer"));
        if (activeLayers.has(l) && activeLayers.size > 1) activeLayers.delete(l);
        else activeLayers.add(l);
        renderLayerFilters();
        renderArchGraph();
      }});
    }});
  }}

  // Architecture SVG Layout (Layered Sugiyama-style columns)
  function renderArchGraph() {{
    const vp = document.getElementById("archViewport");
    const visibleIds = MOD_IDS.filter(id => activeLayers.has(MODULES[id].layer_index));
    const cols = new Map();
    [0, 1, 2, 3, 4].forEach(l => cols.set(l, []));
    visibleIds.forEach(id => cols.get(MODULES[id].layer_index).push(id));

    const colW = 240, colGap = 72, nodeH = 74, rowGap = 24, padX = 48, padY = 82;
    const pos = {{}};
    let colIdx = 0;
    let maxW = 600, maxH = 420;
    const colHeaders = [];

    [0, 1, 2, 3, 4].forEach(layer => {{
      const list = cols.get(layer);
      if (!list || list.length === 0) return;
      list.sort((a, b) => (MODULES[b].imported_by.length + MODULES[b].internal_imports.length) -
                          (MODULES[a].imported_by.length + MODULES[a].internal_imports.length));
      const x = padX + colIdx * (colW + colGap);
      colHeaders.push({{ x, layer, count: list.length }});
      list.forEach((id, r) => {{
        const y = padY + r * (nodeH + rowGap);
        pos[id] = {{ x, y, w: colW, h: nodeH }};
        maxH = Math.max(maxH, y + nodeH + 60);
      }});
      maxW = Math.max(maxW, x + colW + 60);
      colIdx++;
    }});

    const selMod = MODULES[selectedMod];
    const selOut = new Set(selMod ? selMod.internal_imports : []);
    const selIn = new Set(selMod ? selMod.imported_by : []);
    const hasSel = Boolean(selectedMod && pos[selectedMod]);

    let svg = "";
    // Column headers
    colHeaders.forEach(ch => {{
      svg += `<g transform="translate(${{ch.x}}, 48)">
        <rect x="0" y="0" width="${{colW}}" height="24" rx="5" fill="var(--bg-elev)" stroke="${{LAYER_COLORS[ch.layer]}}" stroke-opacity="0.6"/>
        <text x="10" y="16" font-size="11" font-weight="700" fill="${{LAYER_COLORS[ch.layer]}}">${{esc(LAYER_NAMES[ch.layer])}} (${{ch.count}})</text>
      </g>`;
    }});

    // Edges
    DATA.module_edges.forEach(e => {{
      const s = pos[e.source], t = pos[e.target];
      if (!s || !t) return;
      let cls = "edge-path";
      let marker = "url(#arrow)";
      if (hasSel) {{
        if (e.source === selectedMod) {{ cls += " out"; marker = "url(#arrow-out)"; }}
        else if (e.target === selectedMod) {{ cls += " in"; marker = "url(#arrow-in)"; }}
        else {{ cls += " dimmed"; }}
      }}
      let d;
      if (s.x === t.x) {{
        const sx = s.x + s.w, sy = s.y + s.h * 0.5;
        const tx = t.x + t.w, ty = t.y + t.h * 0.5;
        const bulge = 38 + Math.min(48, Math.abs(ty - sy) * 0.14);
        d = `M ${{sx}} ${{sy}} C ${{sx + bulge}} ${{sy}}, ${{tx + bulge}} ${{ty}}, ${{tx}} ${{ty}}`;
      }} else {{
        const forward = s.x < t.x;
        const sx = forward ? s.x + s.w : s.x;
        const tx = forward ? t.x : t.x + t.w;
        const sy = s.y + s.h * 0.5;
        const ty = t.y + t.h * 0.5;
        const mx = (sx + tx) * 0.5;
        d = `M ${{sx}} ${{sy}} C ${{mx}} ${{sy}}, ${{mx}} ${{ty}}, ${{tx}} ${{ty}}`;
      }}
      svg += `<path class="${{cls}}" d="${{d}}" marker-end="${{marker}}"></path>`;
    }});

    // Nodes
    visibleIds.forEach(id => {{
      const m = MODULES[id];
      const p = pos[id];
      const shortName = id.split(".").slice(-1)[0];
      const color = LAYER_COLORS[m.layer_index] || "#60a5fa";
      let cls = "node-card";
      if (id === selectedMod) cls += " selected";
      else if (hasSel && !selOut.has(id) && !selIn.has(id)) cls += " dimmed";

      svg += `<g class="${{cls}}" data-mod="${{esc(id)}}" transform="translate(${{p.x}}, ${{p.y}})">
        <rect class="box" width="${{p.w}}" height="${{p.h}}"></rect>
        <rect x="0" y="0" width="5" height="${{p.h}}" rx="2" fill="${{color}}"></rect>
        <text x="14" y="23" font-size="13" font-weight="700" fill="var(--ink)">${{esc(shortName)}}</text>
        <text x="14" y="40" font-size="10.5" fill="var(--ink-dim)" class="mono">${{esc(m.loc)}} LOC · CC ${{m.complexity_total}}</text>
        <text x="14" y="58" font-size="10.5" fill="var(--ink-faint)">in:${{m.imported_by.length}} · out:${{m.internal_imports.length}} · cls:${{m.classes.length}} · fn:${{m.functions.length}}</text>
      </g>`;
    }});

    vp.innerHTML = svg;
    vp.dataset.w = String(maxW);
    vp.dataset.h = String(maxH);

    vp.querySelectorAll(".node-card").forEach(g => {{
      g.addEventListener("click", ev => {{
        ev.stopPropagation();
        selectModule(g.getAttribute("data-mod"));
      }});
    }});
    applyTransform();
  }}

  function applyTransform() {{
    const vp = document.getElementById("archViewport");
    vp.setAttribute("transform", `translate(${{viewBoxState.x}}, ${{viewBoxState.y}}) scale(${{viewBoxState.scale}})`);
  }}

  function fitArchGraph() {{
    const svgEl = document.getElementById("archSvg");
    const vp = document.getElementById("archViewport");
    const rect = svgEl.getBoundingClientRect();
    const w = Number(vp.dataset.w || 900);
    const h = Number(vp.dataset.h || 500);
    const scale = Math.min(1.05, Math.max(0.35, Math.min((rect.width - 24) / w, (rect.height - 24) / h)));
    viewBoxState = {{
      scale,
      x: Math.max(10, (rect.width - w * scale) * 0.5),
      y: Math.max(10, (rect.height - h * scale) * 0.5)
    }};
    applyTransform();
  }}

  // Pan & Zoom handlers
  const archSvg = document.getElementById("archSvg");
  archSvg.addEventListener("wheel", ev => {{
    ev.preventDefault();
    const factor = ev.deltaY < 0 ? 1.12 : 0.89;
    viewBoxState.scale = Math.min(2.4, Math.max(0.28, viewBoxState.scale * factor));
    applyTransform();
  }}, {{ passive: false }});
  archSvg.addEventListener("mousedown", ev => {{
    isPanning = true;
    panStart = {{ x: ev.clientX - viewBoxState.x, y: ev.clientY - viewBoxState.y }};
  }});
  window.addEventListener("mousemove", ev => {{
    if (!isPanning) return;
    viewBoxState.x = ev.clientX - panStart.x;
    viewBoxState.y = ev.clientY - panStart.y;
    applyTransform();
  }});
  window.addEventListener("mouseup", () => {{ isPanning = false; }});

  document.getElementById("zoomInBtn").addEventListener("click", () => {{
    viewBoxState.scale = Math.min(2.4, viewBoxState.scale * 1.18); applyTransform();
  }});
  document.getElementById("zoomOutBtn").addEventListener("click", () => {{
    viewBoxState.scale = Math.max(0.28, viewBoxState.scale * 0.84); applyTransform();
  }});
  document.getElementById("fitGraphBtn").addEventListener("click", fitArchGraph);
  document.getElementById("copyMermaidBtn").addEventListener("click", () => {{
    const lines = ["flowchart LR"];
    MOD_IDS.forEach(id => {{
      const safe = id.replace(/[^a-zA-Z0-9_]/g, "_");
      lines.push(`  ${{safe}}["${{id}} (${{MODULES[id].loc}} LOC)"]`);
    }});
    DATA.module_edges.forEach(e => {{
      const s = e.source.replace(/[^a-zA-Z0-9_]/g, "_");
      const t = e.target.replace(/[^a-zA-Z0-9_]/g, "_");
      lines.push(`  ${{s}} --> ${{t}}`);
    }});
    const text = lines.join("\\n");
    if (navigator.clipboard && navigator.clipboard.writeText) {{
      navigator.clipboard.writeText(text).then(() => toast("Copied Mermaid graph to clipboard"));
    }} else {{
      toast("Mermaid generated (" + lines.length + " lines)");
    }}
  }});

  // Inspector Drawer
  function selectModule(modId) {{
    if (!MODULES[modId]) return;
    selectedMod = modId;
    renderArchGraph();
    renderInspector(modId);
  }}

  function renderInspector(modId) {{
    const m = MODULES[modId];
    const insp = document.getElementById("inspector");
    if (!m) {{ insp.innerHTML = "<p>Select a module to inspect.</p>"; return; }}
    const color = LAYER_COLORS[m.layer_index] || "#60a5fa";

    const depsHtml = m.internal_imports.length
      ? m.internal_imports.map(d => `<span class="chip" data-jump-mod="${{esc(d)}}">${{esc(d)}}</span>`).join("")
      : `<span class="insp-path">None (leaf module)</span>`;
    const revHtml = m.imported_by.length
      ? m.imported_by.map(d => `<span class="chip" data-jump-mod="${{esc(d)}}">${{esc(d)}}</span>`).join("")
      : `<span class="insp-path">None (root / entry)</span>`;
    const extHtml = m.external_imports.length
      ? m.external_imports.map(d => `<span class="chip ext">${{esc(d)}}</span>`).join("")
      : `<span class="insp-path">Zero third-party imports</span>`;
    const testsHtml = m.test_files.length
      ? m.test_files.map(tf => `<span class="chip ext">${{esc(tf)}}</span>`).join("")
      : `<span class="insp-path">No direct test imports mapped</span>`;

    const clsHtml = m.classes.map(c => `
      <div class="sym-item" data-jump-sym="${{esc(modId + '.' + c.name)}}">
        <div><b>class ${{esc(c.name)}}</b> <span class="insp-path">L${{c.line_start}}</span></div>
        ${{c.docstring ? `<div class="sym-sig">${{esc(c.docstring)}}</div>` : ""}}
        ${{c.methods.length ? `<div class="sym-sig mono">methods: ${{esc(c.methods.map(x => x.name).slice(0, 8).join(", "))}}</div>` : ""}}
      </div>`).join("");

    const fnHtml = m.functions.map(f => `
      <div class="sym-item" data-jump-sym="${{esc(f.qualname)}}">
        <div><b>${{f.is_async ? "async " : ""}}def ${{esc(f.name)}}</b> <span class="insp-path">L${{f.line_start}} · CC ${{f.complexity}}</span></div>
        <div class="sym-sig mono">${{esc(f.signature)}}</div>
        ${{f.docstring ? `<div class="sym-sig">${{esc(f.docstring)}}</div>` : ""}}
      </div>`).join("");

    insp.innerHTML = `
      <div class="insp-header">
        <span class="badge" style="border-color:${{color}};color:${{color}};">${{esc(m.layer)}}</span>
        <div class="insp-title mono">${{esc(m.module_id)}}</div>
        <div class="insp-path">${{esc(m.rel_path)}} · sha:${{esc(m.sha256.slice(0, 8))}}</div>
        <p style="margin:8px 0 0;font-size:12.5px;color:var(--ink-dim);">${{esc(m.summary)}}</p>
      </div>
      <div class="insp-metrics">
        <div class="insp-m"><b>${{m.loc}}</b><span>LOC</span></div>
        <div class="insp-m"><b>${{m.complexity_total}}</b><span>CC Sum</span></div>
        <div class="insp-m"><b>${{m.imported_by.length}}</b><span>Fan-In</span></div>
        <div class="insp-m"><b>${{m.internal_imports.length}}</b><span>Fan-Out</span></div>
      </div>
      <div class="insp-sec"><h3>Imports (Internal)</h3><div class="chip-list">${{depsHtml}}</div></div>
      <div class="insp-sec"><h3>Imported By</h3><div class="chip-list">${{revHtml}}</div></div>
      <div class="insp-sec"><h3>External Packages</h3><div class="chip-list">${{extHtml}}</div></div>
      <div class="insp-sec"><h3>Covering Tests (${{m.test_count}} funcs)</h3><div class="chip-list">${{testsHtml}}</div></div>
      ${{m.classes.length ? `<div class="insp-sec"><h3>Classes (${{m.classes.length}})</h3>${{clsHtml}}</div>` : ""}}
      ${{m.functions.length ? `<div class="insp-sec"><h3>Functions (${{m.functions.length}})</h3>${{fnHtml}}</div>` : ""}}
    `;

    insp.querySelectorAll("[data-jump-mod]").forEach(el => {{
      el.addEventListener("click", () => selectModule(el.getAttribute("data-jump-mod")));
    }});
    insp.querySelectorAll("[data-jump-sym]").forEach(el => {{
      el.addEventListener("click", () => {{
        const symId = el.getAttribute("data-jump-sym");
        focusCallSymbol(symId);
        switchTab("calls");
      }});
    }});
  }}

  // TAB 2: Call Graph Explorer
  const callersOf = new Map(), calleesOf = new Map();
  CALL_EDGES.forEach(e => {{
    if (!calleesOf.has(e.source)) calleesOf.set(e.source, []);
    if (!callersOf.has(e.target)) callersOf.set(e.target, []);
    calleesOf.get(e.source).push(e.target);
    callersOf.get(e.target).push(e.source);
  }});
  const symIdsSorted = Object.keys(SYMBOLS).sort((a, b) => {{
    const da = (callersOf.get(a)?.length || 0) + (calleesOf.get(a)?.length || 0);
    const db = (callersOf.get(b)?.length || 0) + (calleesOf.get(b)?.length || 0);
    return db - da || a.localeCompare(b);
  }});

  const symSelect = document.getElementById("symSelect");
  symSelect.innerHTML = symIdsSorted.map(id => {{
    const deg = (callersOf.get(id)?.length || 0) + (calleesOf.get(id)?.length || 0);
    return `<option value="${{esc(id)}}">${{esc(id)}} (${{deg}} links)</option>`;
  }}).join("");
  symSelect.addEventListener("change", () => focusCallSymbol(symSelect.value));

  function focusCallSymbol(symId) {{
    if (!SYMBOLS[symId]) return;
    symSelect.value = symId;
    const sym = SYMBOLS[symId];
    const callers = (callersOf.get(symId) || []).slice(0, 14);
    const callees = (calleesOf.get(symId) || []).slice(0, 14);
    document.getElementById("callStatsBadge").textContent =
      `${{callers.length}} caller(s) -> focus -> ${{callees.length}} callee(s)`;

    const vp = document.getElementById("callViewport");
    const colW = 240, h = 54, gap = 14;
    const leftX = 36, midX = 340, rightX = 644;
    const rows = Math.max(callers.length, callees.length, 1);
    const totalH = Math.max(240, rows * (h + gap) + 60);
    const midY = Math.round(totalH * 0.5 - 38);

    let svg = `
      <text x="${{leftX}}" y="26" font-size="11" font-weight="700" fill="var(--ink-faint)">CALLERS (${{callers.length}})</text>
      <text x="${{midX}}" y="26" font-size="11" font-weight="700" fill="var(--accent)">FOCUSED SYMBOL</text>
      <text x="${{rightX}}" y="26" font-size="11" font-weight="700" fill="var(--ink-faint)">CALLEES (${{callees.length}})</text>
    `;

    // Focus box
    svg += `<g transform="translate(${{midX}}, ${{midY}})">
      <rect width="${{colW}}" height="78" rx="8" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="2.2"></rect>
      <text x="12" y="24" font-size="13" font-weight="800" fill="var(--ink)">${{esc(sym.name)}}</text>
      <text x="12" y="42" font-size="10.5" fill="var(--ink-dim)" class="mono">${{esc(sym.module)}}:L${{sym.line}}</text>
      <text x="12" y="60" font-size="10.5" fill="var(--ink-faint)">${{esc(sym.kind)}} · CC ${{sym.complexity}}</text>
    </g>`;

    callers.forEach((cid, idx) => {{
      const y = 44 + idx * (h + gap);
      const c = SYMBOLS[cid];
      svg += `<path d="M ${{leftX + colW}} ${{y + h/2}} C ${{leftX + colW + 32}} ${{y + h/2}}, ${{midX - 32}} ${{midY + 39}}, ${{midX}} ${{midY + 39}}" fill="none" stroke="var(--accent)" stroke-width="1.6" marker-end="url(#carrow)"></path>`;
      svg += `<g class="node-card" data-call-sym="${{esc(cid)}}" transform="translate(${{leftX}}, ${{y}})">
        <rect class="box" width="${{colW}}" height="${{h}}"></rect>
        <text x="10" y="22" font-size="12" font-weight="700" fill="var(--ink)">${{esc(c.name)}}</text>
        <text x="10" y="39" font-size="10" fill="var(--ink-dim)" class="mono">${{esc(c.module)}}:L${{c.line}}</text>
      </g>`;
    }});

    callees.forEach((tid, idx) => {{
      const y = 44 + idx * (h + gap);
      const t = SYMBOLS[tid];
      svg += `<path d="M ${{midX + colW}} ${{midY + 39}} C ${{midX + colW + 32}} ${{midY + 39}}, ${{rightX - 32}} ${{y + h/2}}, ${{rightX}} ${{y + h/2}}" fill="none" stroke="var(--cyan)" stroke-width="1.6" marker-end="url(#carrow)"></path>`;
      svg += `<g class="node-card" data-call-sym="${{esc(tid)}}" transform="translate(${{rightX}}, ${{y}})">
        <rect class="box" width="${{colW}}" height="${{h}}"></rect>
        <text x="10" y="22" font-size="12" font-weight="700" fill="var(--ink)">${{esc(t.name)}}</text>
        <text x="10" y="39" font-size="10" fill="var(--ink-dim)" class="mono">${{esc(t.module)}}:L${{t.line}}</text>
      </g>`;
    }});

    vp.innerHTML = svg;
    vp.querySelectorAll("[data-call-sym]").forEach(el => {{
      el.addEventListener("click", () => focusCallSymbol(el.getAttribute("data-call-sym")));
    }});
    if (MODULES[sym.module]) renderInspector(sym.module);
  }}

  // TAB 3: DeepWiki & Execution Flows
  function renderWiki() {{
    const s = DATA.meta.stats;
    const notesHtml = (DATA.architecture_notes || []).map(n => `<li style="margin-bottom:6px;">${{esc(n)}}</li>`).join("");
    const flowsHtml = (DATA.flows || []).map(fl => `
      <div class="section-card">
        <h2>${{esc(fl.title)}}</h2>
        <div class="flow-steps">
          ${{fl.steps.map((st, idx) => `
            <div class="flow-step" data-flow-sym="${{esc(st.symbol)}}">
              <div class="step-num">Step ${{idx + 1}} · ${{esc(st.layer)}}</div>
              <div class="step-sym mono">${{esc(st.name)}}</div>
              <div class="insp-path">${{esc(st.module)}}:L${{st.line}}</div>
              <div class="step-doc">${{esc(st.summary)}}</div>
            </div>`).join("")}}
        </div>
      </div>`).join("");

    const readHtml = (DATA.reading_order || []).map(r => `
      <tr style="cursor:pointer;" data-read-mod="${{esc(r.module_id)}}">
        <td><b>#${{r.step}}</b></td>
        <td class="mono">${{esc(r.module_id)}}</td>
        <td><span class="badge">${{esc(r.layer)}}</span></td>
        <td class="mono">${{r.loc}}</td>
        <td>${{esc(r.reason)}}</td>
      </tr>`).join("");

    document.getElementById("wikiContent").innerHTML = `
      <div class="kpi-grid">
        <div class="kpi"><div class="kpi-label">Modules</div><div class="kpi-val">${{s.modules}}</div></div>
        <div class="kpi"><div class="kpi-label">Lines of Code</div><div class="kpi-val">${{s.total_loc}}</div></div>
        <div class="kpi"><div class="kpi-label">Classes</div><div class="kpi-val">${{s.classes}}</div></div>
        <div class="kpi"><div class="kpi-label">Functions / Methods</div><div class="kpi-val">${{s.functions}}</div></div>
        <div class="kpi"><div class="kpi-label">Dependency Edges</div><div class="kpi-val">${{s.internal_edges}}</div></div>
        <div class="kpi"><div class="kpi-label">Test Functions</div><div class="kpi-val">${{s.test_functions}}</div></div>
      </div>
      <div class="section-card">
        <h2>Executive Overview</h2>
        <p style="margin:0 0 10px;color:var(--ink-dim);">${{esc(DATA.meta.description || "Static + multi-pass architectural anatomy.")}}</p>
        <ul style="margin:0;padding-left:18px;">${{notesHtml}}</ul>
      </div>
      ${{flowsHtml}}
      <div class="section-card">
        <h2>Recommended Onboarding Reading Order</h2>
        <table class="data-table">
          <thead><tr><th>#</th><th>Module</th><th>Layer</th><th>LOC</th><th>Why Read Here</th></tr></thead>
          <tbody>${{readHtml}}</tbody>
        </table>
      </div>
    `;
    document.querySelectorAll("[data-flow-sym]").forEach(el => {{
      el.addEventListener("click", () => {{
        focusCallSymbol(el.getAttribute("data-flow-sym"));
        switchTab("calls");
      }});
    }});
    document.querySelectorAll("[data-read-mod]").forEach(el => {{
      el.addEventListener("click", () => {{
        selectModule(el.getAttribute("data-read-mod"));
        switchTab("graph");
      }});
    }});
  }}

  // TAB 4: Metrics & SVG Bar Charts
  function renderMetrics() {{
    const modsByCC = MOD_IDS.map(id => MODULES[id]).sort((a, b) => b.complexity_total - a.complexity_total);
    const maxCC = Math.max(1, ...modsByCC.map(m => m.complexity_total));
    const maxLOC = Math.max(1, ...modsByCC.map(m => m.loc));

    const barH = 26, rowH = 34, labelW = 210, chartW = 540;
    const svgH = modsByCC.length * rowH + 24;
    let bars = "";
    modsByCC.forEach((m, idx) => {{
      const y = 12 + idx * rowH;
      const ccW = Math.max(4, Math.round((m.complexity_total / maxCC) * chartW));
      const locW = Math.max(4, Math.round((m.loc / maxLOC) * chartW));
      const color = LAYER_COLORS[m.layer_index] || "#60a5fa";
      bars += `<g style="cursor:pointer;" data-m-mod="${{esc(m.module_id)}}">
        <text x="${{labelW - 10}}" y="${{y + 16}}" text-anchor="end" font-size="11.5" fill="var(--ink)" class="mono">${{esc(m.module_id)}}</text>
        <rect x="${{labelW}}" y="${{y + 2}}" width="${{ccW}}" height="11" rx="3" fill="${{color}}"></rect>
        <text x="${{labelW + ccW + 6}}" y="${{y + 11}}" font-size="10.5" fill="var(--ink-dim)">CC ${{m.complexity_total}}</text>
        <rect x="${{labelW}}" y="${{y + 15}}" width="${{locW}}" height="7" rx="2" fill="var(--border-strong)"></rect>
        <text x="${{labelW + locW + 6}}" y="${{y + 22}}" font-size="10" fill="var(--ink-faint)">${{m.loc}} LOC</text>
      </g>`;
    }});

    const rowsHtml = modsByCC.map(m => `
      <tr style="cursor:pointer;" data-m-mod="${{esc(m.module_id)}}">
        <td class="mono">${{esc(m.module_id)}}</td>
        <td><span class="badge">${{esc(m.layer)}}</span></td>
        <td class="mono">${{m.loc}}</td>
        <td class="mono">${{m.complexity_total}} (max ${{m.complexity_max}})</td>
        <td class="mono">${{m.imported_by.length}} / ${{m.internal_imports.length}}</td>
        <td class="mono">${{m.test_files.length}} file(s) · ${{m.test_count}} tests</td>
      </tr>`).join("");

    document.getElementById("metricsContent").innerHTML = `
      <div class="section-card">
        <h2>Complexity (Top Bar) &amp; Size (Bottom Bar) Hotspots</h2>
        <div style="overflow-x:auto;">
          <svg width="${{labelW + chartW + 90}}" height="${{svgH}}">${{bars}}</svg>
        </div>
      </div>
      <div class="section-card">
        <h2>Module Coupling &amp; Test Coverage Matrix</h2>
        <table class="data-table">
          <thead><tr><th>Module</th><th>Layer</th><th>LOC</th><th>Cyclomatic</th><th>Fan-In / Out</th><th>Test Coverage</th></tr></thead>
          <tbody>${{rowsHtml}}</tbody>
        </table>
      </div>
    `;
    document.querySelectorAll("[data-m-mod]").forEach(el => {{
      el.addEventListener("click", () => selectModule(el.getAttribute("data-m-mod")));
    }});
  }}

  // TAB 5: Glossary
  function renderGlossary() {{
    const rows = (DATA.glossary || []).map(g => `
      <tr style="cursor:pointer;" data-g-mod="${{esc(g.module)}}">
        <td class="mono"><b>${{esc(g.term)}}</b></td>
        <td><span class="badge">${{esc(g.kind)}}</span></td>
        <td class="mono">${{esc(g.module)}}:L${{g.line}}</td>
        <td>${{esc(g.definition)}}</td>
      </tr>`).join("");
    document.getElementById("glossaryContent").innerHTML = `
      <div class="section-card">
        <h2>Domain Glossary &amp; Key Data Contracts (${{(DATA.glossary || []).length}} terms)</h2>
        <table class="data-table">
          <thead><tr><th>Term</th><th>Kind</th><th>Defined In</th><th>Role / Definition</th></tr></thead>
          <tbody>${{rows || "<tr><td colspan='4'>No public classes extracted.</td></tr>"}}</tbody>
        </table>
      </div>`;
    document.querySelectorAll("[data-g-mod]").forEach(el => {{
      el.addEventListener("click", () => {{
        selectModule(el.getAttribute("data-g-mod"));
        switchTab("graph");
      }});
    }});
  }}

  // Global Fuzzy Search
  const searchInput = document.getElementById("globalSearch");
  const searchRes = document.getElementById("searchResults");
  const searchIndex = [];
  MOD_IDS.forEach(id => searchIndex.push({{ type: "module", id, name: id, sub: MODULES[id].summary }}));
  Object.values(SYMBOLS).forEach(s => searchIndex.push({{ type: "symbol", id: s.id, name: s.name, sub: s.module + ":L" + s.line + " " + s.docstring }}));

  searchInput.addEventListener("input", () => {{
    const q = searchInput.value.trim().toLowerCase();
    if (!q) {{ searchRes.classList.remove("open"); return; }}
    const hits = searchIndex.filter(it =>
      it.name.toLowerCase().includes(q) || it.sub.toLowerCase().includes(q)
    ).slice(0, 14);
    if (!hits.length) {{
      searchRes.innerHTML = `<div class="sr-item"><div class="sr-meta">No matches for "${{esc(q)}}"</div></div>`;
    }} else {{
      searchRes.innerHTML = hits.map(h => `
        <div class="sr-item" data-sr-type="${{h.type}}" data-sr-id="${{esc(h.id)}}">
          <div class="sr-name mono">[${{h.type}}] ${{esc(h.name)}}</div>
          <div class="sr-meta">${{esc(h.sub.slice(0, 110))}}</div>
        </div>`).join("");
    }}
    searchRes.classList.add("open");
    searchRes.querySelectorAll(".sr-item[data-sr-id]").forEach(el => {{
      el.addEventListener("click", () => {{
        const t = el.getAttribute("data-sr-type");
        const id = el.getAttribute("data-sr-id");
        searchRes.classList.remove("open");
        searchInput.value = "";
        if (t === "module") {{ selectModule(id); switchTab("graph"); }}
        else {{ focusCallSymbol(id); switchTab("calls"); }}
      }});
    }});
  }});
  document.addEventListener("keydown", ev => {{
    if (ev.key === "/" && document.activeElement !== searchInput) {{
      ev.preventDefault(); searchInput.focus();
    }} else if (ev.key === "Escape") {{
      searchRes.classList.remove("open"); searchInput.blur();
    }}
  }});
  document.addEventListener("click", ev => {{
    if (!ev.target.closest(".search-box")) searchRes.classList.remove("open");
  }});

  // Initial render
  renderLayerFilters();
  renderArchGraph();
  fitArchGraph();
  if (selectedMod) renderInspector(selectedMod);
  if (symIdsSorted.length) focusCallSymbol(symIdsSorted[0]);
  renderWiki();
  renderMetrics();
  renderGlossary();
}})();
</script>
</body>
</html>
"""
