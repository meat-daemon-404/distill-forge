# distill-forge — Permanent Offline Token-to-Asset Forge

**Live Web Hub (GitHub Pages):** [https://meat-daemon-404.github.io/distill-forge/](https://meat-daemon-404.github.io/distill-forge/) · [Dataset Browser](https://meat-daemon-404.github.io/distill-forge/dataset-browser.html) · [Explore Lab Portal](https://meat-daemon-404.github.io/distill-forge/portal.html) · [Repo2Gal DeepWiki](https://meat-daemon-404.github.io/distill-forge/repo2gal-anatomy.html)

Turn perishable LLM API tokens into **permanent, zero-runtime-cost offline assets**:

1. **Module A — Synthetic CoT Dataset Distillation Factory** (`dataset_gen.py`, `judge.py`, `export_hf.py`)
   - Multi-stage pipeline: **Seed Task Generator** -> **Multi-Path CoT Solver** (4 diverse reasoning personas) -> **Isolated AST & Subprocess Execution Verifier** -> **Independent LLM-as-Judge Scoring** -> **3-Layer Deduplication** (exact code hash + canonical α-normalized AST fingerprint + 4-gram Jaccard) & **Top-K Selection** -> **HuggingFace / ShareGPT / ChatML / Alpaca Exporter** + **LoRA/QLoRA Fine-Tuning Config** (`configs/lora_qwen_7b.yaml`).
2. **Module B — Interactive DeepWiki, Codebase Anatomy & Multi-Repo Portal** (`code_anatomy.py`, `anatomy_html.py`, `portal.py`)
   - Static Python AST + internal/external dependency graph + symbol-level call graph + Tarjan SCC cycle detector + test coverage mapper + optional multi-pass LLM DeepWiki summarizer -> compiles into a **single self-contained, zero-CDN interactive HTML5/SVG explorer** (Blueprint Dark / Daylight Paper themes, pan/zoom architecture graph, interactive Callers -> Focus -> Callees call graph, execution flow cards, SVG complexity charts, glossary, `/` fuzzy search) plus a **Multi-Repo Explore Lab Portal**.

Zero mandatory third-party Python dependencies (pure Python 3.10+ stdlib).

---

## Architecture

```text
distill-forge/
├── distill_forge/
│   ├── llm_client.py         # OpenAI-compatible client (fallback chains, SHA-256 disk cache, token budget cap)
│   ├── dataset_gen.py        # SeedTaskGenerator, MultiPathSolver, AST safety/complexity/fingerprint, isolated sandbox verifier
│   ├── judge.py              # IndependentJudge (LLM or heuristic), 3-layer dedup, Top-K selector
│   ├── export_hf.py          # ShareGPT / ChatML / Alpaca / HF exporter + stratified splits + dataset_info.json
│   ├── dataset_browser.py    # Zero-CDN Vercel-styled interactive Dataset & Eval Browser (`browse`)
│   ├── code_anatomy.py       # Static AST + dependency/call-graph + Tarjan SCC + flow tracer + multi-pass LLM summarizer
│   ├── anatomy_html.py       # Zero-CDN single-file interactive HTML5/SVG renderer
│   ├── portal.py             # Multi-repo Explore Lab Portal + per-repo standalone DeepWiki generator
│   ├── seed_bank*.py         # 2,727 curated Python + 375 C++20 CoT problems across 45 domains (Consensus, DB, Compilers, GFX, Bio, Robotics, Crypto, DSP, SQLite, Async, Sec & Algos)
│   ├── cpp_verifier.py       # Real C++20 g++ (-std=c++20 -O2 -Wall -Wextra) compiler & execution verifier
│   └── cli.py                # Unified CLI (`python -m distill_forge {distill|export|browse|anatomy|portal}`)
├── configs/
│   └── lora_qwen_7b.yaml     # Ready-to-run LLaMA-Factory LoRA / QLoRA config for Qwen2.5-Coder-7B-Instruct
├── artifacts/
│   ├── sample_distilled_coding_cot.jsonl   # 2,727/2,727 execution-verified Python CoT samples across 45 domains (mean 9.194/10)
│   ├── sample_distilled_cpp20_cot.jsonl    # 375/375 g++ -std=c++20 compiled & executed C++20 systems/algo CoT companion samples
│   ├── dataset-browser.html                # Zero-CDN Vercel-styled interactive CoT Dataset & Eval Browser
│   ├── hf_export/                          # Exported ShareGPT + ChatML train/val splits, dataset_info.json, DATASET_CARD.md
│   ├── repo2gal-anatomy.html               # Live offline interactive DeepWiki generated from d:\explore\Repo2Gal
│   ├── explore-lab-portal.html             # Multi-repo Explore Lab Architecture Portal across 5 repositories
│   └── anatomies/                          # Standalone zero-CDN anatomy HTMLs for all 5 Explore Lab repos
└── tests/                    # Full pytest suite covering AST safety, sandbox verification, dedup, export, anatomy, portal & artifacts
```

---

## Verified Starter Artifacts (Generated End-to-End)

| Artifact | Summary |
| --- | --- |
| `artifacts/sample_distilled_coding_cot.jsonl` | **2,727/2,727 execution-verified** Python, Distributed Consensus, Database Internals, Compiler IR/SSA, Graphics/BVH, Bioinformatics, Robotics/Control, DSP, SQLite3, Distributed Systems, ML/Numerical, Storage Engines, Asyncio, Type-System, Performance/RCA, Frontend, CLI Automation, Algorithm, Graph, Flow, DP, Number Theory, Bitwise, String, Geometry, Formal/Property-Testing, Cryptography, Networking & Defensive Security CoT records across **45 domains** (0 failures, 2,727 unique prompt hashes & AST fingerprints, mean rubric score **9.194 / 10.0**). |
| `artifacts/sample_distilled_cpp20_cot.jsonl` | **375/375 C++20 `g++` compiled & executed** companion CoT records (`std::span`, `concepts`, `std::ranges`, `std::jthread`, `std::barrier`, `std::latch`, lock-free queues, `std::bit_cast`, `consteval`, RAII arena, Dinic/MCMF/A*, Fenwick/SegTree, Ring/SkipList, coroutines/SIMD/bitops). |
| `artifacts/dataset-browser.html` | Zero-CDN Vercel-styled interactive CoT Dataset & Eval Browser (Light/Dark toggle, SVG domain bar chart across 45 domains, score histogram, `/` fuzzy search, `<think>` + code + test assertion drawer, 1-click ShareGPT/ChatML JSON copy). |
| `artifacts/hf_export/` | Stratified train/val splits (**2,315 train / 412 val**) in **ShareGPT** (`<think>...</think>`) and **ChatML**, plus LLaMA-Factory `dataset_info.json` and `DATASET_CARD.md`. |
| `artifacts/repo2gal-anatomy.html` | **252 KB zero-CDN** interactive DeepWiki generated read-only from `d:\explore\Repo2Gal` (15 modules, 4,403 LOC, 22 classes, 165 functions, 39 internal edges, 0 circular dependencies, 264 mapped tests, 4 traced execution flows, 21 glossary terms). |
| `artifacts/explore-lab-portal.html` | **1.46 MB zero-CDN** unified Explore Lab Architecture Portal across **5 repositories** (`repo2gal`, `santa-2026-evolve`, `lean-hunter`, `agent-guardrail-suite`, `distill-forge`: **197 modules, 209,210 LOC, 101 classes, 1,002 functions, 380 dependency edges, 0 import cycles, 386 mapped tests**) + 5 linked standalone HTMLs in `artifacts/anatomies/`. |

---

## Quickstart & Overnight Token-Burning Commands

### 1. Run the Test Suite

```powershell
# Windows PowerShell 5.1
Set-Location d:\explore\ai-infra\distill-forge
python -m pytest -v
```

### 2. Module A — Overnight Synthetic CoT Distillation Run

Set your OpenAI-compatible credentials (works with OpenAI, DeepSeek, Qwen/DashScope, OpenRouter, local vLLM/Ollama), enable SHA-256 disk caching + resumable candidate checkpoints + a hard token budget cap, and let it burn tokens safely overnight:

```powershell
# Windows PowerShell 5.1 — Overnight Multi-Path CoT Distillation + LLM-as-Judge
Set-Location d:\explore\ai-infra\distill-forge
$env:DISTILL_BASE_URL = "https://api.openai.com/v1"
$env:DISTILL_API_KEY  = "sk-your-key"
$env:DISTILL_MODEL    = "deepseek-reasoner,gpt-4o-mini"

python -m distill_forge distill `
  --output artifacts\overnight_coding_cot.jsonl `
  --candidates-log artifacts\overnight_candidates.ckpt.jsonl `
  --paths 4 `
  --top-k 2 `
  --min-score 8.2 `
  --expand-categories "dynamic_programming,graphs,systems_design,parsing_compilers,trees,number_theory" `
  --expand-count 10 `
  --llm-judge `
  --cache-dir .cache\llm_distill `
  --max-tokens-budget 5000000
```

Export the resulting verified dataset to HuggingFace / LLaMA-Factory ShareGPT format and launch LoRA fine-tuning:

```powershell
python -m distill_forge export `
  --input artifacts\overnight_coding_cot.jsonl `
  --output-dir artifacts\hf_export `
  --format sharegpt `
  --reasoning-tags

# Train Qwen2.5-Coder-7B-Instruct LoRA (or uncomment 4-bit QLoRA in configs/lora_qwen_7b.yaml for 8GB GPUs)
llamafactory-cli train configs\lora_qwen_7b.yaml
```

To run **100% offline** (re-verifies all 2,727 curated CoT samples in isolated subprocesses, rebuilds `sample_distilled_coding_cot.jsonl`, and builds the interactive Dataset & Eval Browser):

```powershell
python -m distill_forge distill --offline --output artifacts\sample_distilled_coding_cot.jsonl --min-score 8.0
python -m distill_forge browse --input artifacts\sample_distilled_coding_cot.jsonl --output artifacts\dataset-browser.html
```

### 3. Module B — Single-Repo Anatomy & Multi-Repo Explore Lab Portal

Generate a zero-CDN offline architecture & call-graph site for a single repository or across multiple repositories:

```powershell
# Single-repo offline AST + Call-Graph + DeepWiki build
python -m distill_forge anatomy `
  --repo d:\explore\Repo2Gal `
  --output artifacts\repo2gal-anatomy.html `
  --offline

# Multi-repo Explore Lab Portal (offline or add --use-llm for multi-pass LLM DeepWiki summaries)
python -m distill_forge portal `
  --repos d:\explore\Repo2Gal d:\explore\hackathons\santa-2026-evolve d:\explore\ai-infra\lean-hunter d:\explore\ai-infra\redteam-arena d:\explore\ai-infra\distill-forge `
  --output artifacts\explore-lab-portal.html `
  --exclude "proofs,solved,pr_ready,state,logs,archive,reports,artifacts" `
  --offline
```

Open `artifacts\explore-lab-portal.html` or `artifacts\repo2gal-anatomy.html` directly in Edge/Chrome/Firefox — zero network requests, press `/` anywhere for instant fuzzy search.
