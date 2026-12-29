"""Unified CLI for distill-forge (Module A Distillation/Export + Module B Codebase Anatomy)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Sequence

from .code_anatomy import build_codebase_anatomy
from .dataset_browser import build_dataset_browser
from .dataset_gen import SeedTaskGenerator, run_distillation_pipeline
from .export_hf import export_dataset
from .judge import IndependentJudge, judge_dedup_and_filter, save_distilled_jsonl
from .llm_client import LLMConfig, OpenAICompatClient
from .portal import build_explore_portal
from .seed_bank import build_verified_curated_candidates, get_curated_seed_tasks


def _build_llm(args: argparse.Namespace) -> OpenAICompatClient | None:
    if getattr(args, "offline", False):
        return None
    models_raw = getattr(args, "model", None)
    models = tuple(m.strip() for m in models_raw.split(",") if m.strip()) if models_raw else None
    cfg = LLMConfig()
    if getattr(args, "base_url", None):
        cfg.base_url = args.base_url
    if getattr(args, "api_key", None):
        cfg.api_key = args.api_key
    if models:
        cfg.models = models
    if getattr(args, "max_tokens_budget", None):
        cfg.max_total_tokens = int(args.max_tokens_budget)
    if getattr(args, "cache_dir", None):
        cfg.cache_dir = Path(args.cache_dir)
    client = OpenAICompatClient(cfg)
    return client if client.is_configured else None


def cmd_distill(args: argparse.Namespace) -> int:
    llm = _build_llm(args)
    output_path = Path(args.output)
    candidates_path = Path(args.candidates_log) if args.candidates_log else output_path.with_suffix(".candidates.jsonl")

    if args.offline or llm is None:
        print("[distill-forge] Running offline curated verification + judging + dedup pipeline...")
        candidates = build_verified_curated_candidates(timeout_s=args.timeout)
    else:
        if args.seeds:
            tasks = SeedTaskGenerator.load_jsonl(Path(args.seeds))
        else:
            tasks = get_curated_seed_tasks()
        if args.expand_categories:
            cats = [c.strip() for c in args.expand_categories.split(",") if c.strip()]
            gen = SeedTaskGenerator(llm=llm)
            new_tasks = gen.expand_with_llm(
                cats,
                count_per_category=args.expand_count,
                existing_ids={t.task_id for t in tasks},
            )
            tasks.extend(new_tasks)
            print(f"[distill-forge] Expanded seed pool by {len(new_tasks)} LLM-synthesized tasks.")

        candidates = run_distillation_pipeline(
            tasks,
            llm=llm,
            output_candidates_path=candidates_path,
            num_paths=args.paths,
            timeout_s=args.timeout,
            resume=not args.no_resume,
            progress_cb=lambda msg: print(f"[distill-forge] {msg}"),
        )

    judge_llm = llm if (args.llm_judge and llm is not None) else None
    judge = IndependentJudge(llm=judge_llm)
    records, stats = judge_dedup_and_filter(
        candidates,
        judge=judge,
        use_llm_judge=bool(judge_llm is not None),
        require_verified=True,
        min_score=args.min_score,
        top_k_per_task=args.top_k,
        jaccard_threshold=args.jaccard_threshold,
    )
    save_distilled_jsonl(records, output_path)
    summary = {
        "output": str(output_path),
        "records_saved": len(records),
        "filter_stats": stats.to_dict(),
        "token_usage": llm.usage.to_dict() if llm else {"total_tokens": 0},
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


def cmd_export(args: argparse.Namespace) -> int:
    res = export_dataset(
        Path(args.input),
        Path(args.output_dir),
        fmt=args.format,
        val_ratio=args.val_ratio,
        reasoning_tags=args.reasoning_tags,
        dataset_name=args.dataset_name,
        seed=args.seed,
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0


def cmd_anatomy(args: argparse.Namespace) -> int:
    llm = _build_llm(args)
    use_llm = bool(args.use_llm and llm is not None)
    extra_excludes = [x.strip() for x in (args.exclude or "").split(",") if x.strip()]
    res = build_codebase_anatomy(
        Path(args.repo),
        Path(args.output),
        llm=llm,
        use_llm=use_llm,
        output_json=Path(args.json_out) if args.json_out else None,
        include_tests_as_nodes=args.include_tests,
        extra_excludes=extra_excludes,
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0


def cmd_portal(args: argparse.Namespace) -> int:
    llm = _build_llm(args)
    use_llm = bool(args.use_llm and llm is not None)
    extra_excludes = [x.strip() for x in (args.exclude or "").split(",") if x.strip()]
    repos = [Path(r) for r in args.repos]
    res = build_explore_portal(
        repos,
        Path(args.output),
        anatomies_dir=Path(args.anatomies_dir) if args.anatomies_dir else None,
        llm=llm,
        use_llm=use_llm,
        extra_excludes=extra_excludes,
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0


def cmd_browse(args: argparse.Namespace) -> int:
    res = build_dataset_browser(
        input_jsonl=Path(args.input),
        output_html=Path(args.output),
        title=args.title,
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="distill-forge",
        description="Permanent Offline Token-to-Asset Forge: Synthetic CoT Distillation + Interactive Codebase Anatomy",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # distill
    p_dist = sub.add_parser("distill", help="Run Module A synthetic CoT distillation, AST/exec verification, judging & dedup")
    p_dist.add_argument("--output", "-o", required=True, help="Output verified distilled JSONL path")
    p_dist.add_argument("--seeds", help="Optional input seed tasks JSONL (defaults to 36 curated seeds)")
    p_dist.add_argument("--candidates-log", help="Resumable checkpoint JSONL for raw candidates")
    p_dist.add_argument("--paths", type=int, default=3, help="Multi-path CoT trajectories per task (default: 3)")
    p_dist.add_argument("--top-k", type=int, default=1, help="Top-K verified candidates kept per task (default: 1)")
    p_dist.add_argument("--min-score", type=float, default=7.5, help="Minimum judge score out of 10 (default: 7.5)")
    p_dist.add_argument("--jaccard-threshold", type=float, default=0.85, help="Near-duplicate Jaccard cutoff")
    p_dist.add_argument("--timeout", type=float, default=5.0, help="Per-candidate execution timeout in seconds")
    p_dist.add_argument("--expand-categories", help="Comma-separated categories to synthesize extra LLM seed tasks")
    p_dist.add_argument("--expand-count", type=int, default=2, help="New LLM seed tasks per category")
    p_dist.add_argument("--offline", action="store_true", help="Run offline curated verification without calling external LLM")
    p_dist.add_argument("--llm-judge", action="store_true", help="Use live LLM-as-Judge instead of heuristic scorer")
    p_dist.add_argument("--no-resume", action="store_true", help="Disable resumable checkpointing")
    p_dist.add_argument("--base-url", help="OpenAI-compatible base URL")
    p_dist.add_argument("--api-key", help="API key (or set DISTILL_API_KEY / OPENAI_API_KEY)")
    p_dist.add_argument("--model", help="Comma-separated model fallback chain")
    p_dist.add_argument("--cache-dir", help="Disk cache directory for resumable LLM responses")
    p_dist.add_argument("--max-tokens-budget", type=int, help="Hard cumulative token stop cap")
    p_dist.set_defaults(func=cmd_distill)

    # export
    p_exp = sub.add_parser("export", help="Convert verified distilled JSONL to HuggingFace / ShareGPT / ChatML / Alpaca")
    p_exp.add_argument("--input", "-i", required=True, help="Input distilled JSONL path")
    p_exp.add_argument("--output-dir", "-o", required=True, help="Output directory for splits + dataset_info.json")
    p_exp.add_argument("--format", "-f", choices=("sharegpt", "chatml", "alpaca", "hf"), default="sharegpt")
    p_exp.add_argument("--val-ratio", type=float, default=0.15, help="Validation split fraction (default: 0.15)")
    p_exp.add_argument("--reasoning-tags", action="store_true", default=True, help="Wrap CoT in <think>...</think> tags")
    p_exp.add_argument("--no-reasoning-tags", dest="reasoning_tags", action="store_false")
    p_exp.add_argument("--dataset-name", default="distill_forge_coding_cot")
    p_exp.add_argument("--seed", type=int, default=42)
    p_exp.set_defaults(func=cmd_export)

    # anatomy
    p_anat = sub.add_parser("anatomy", help="Run Module B interactive DeepWiki & codebase anatomy HTML5/SVG generator")
    p_anat.add_argument("--repo", "-r", required=True, help="Target repository directory (read-only)")
    p_anat.add_argument("--output", "-o", required=True, help="Output single-file HTML path")
    p_anat.add_argument("--json-out", help="Optional path to also write structured anatomy JSON IR")
    p_anat.add_argument("--exclude", help="Comma-separated extra directory names to exclude")
    p_anat.add_argument("--include-tests", action="store_true", help="Include test modules as graph nodes")
    p_anat.add_argument("--use-llm", action="store_true", help="Enable multi-pass LLM DeepWiki summarization")
    p_anat.add_argument("--offline", action="store_true", help="Force offline static-AST DeepWiki synthesis")
    p_anat.add_argument("--base-url", help="OpenAI-compatible base URL")
    p_anat.add_argument("--api-key", help="API key")
    p_anat.add_argument("--model", help="Comma-separated model chain")
    p_anat.add_argument("--cache-dir", help="Disk cache directory for resumable LLM summaries")
    p_anat.add_argument("--max-tokens-budget", type=int, help="Hard token budget cap")
    p_anat.set_defaults(func=cmd_anatomy)

    # portal
    p_port = sub.add_parser("portal", help="Build unified multi-repo Explore Lab interactive HTML5/SVG portal")
    p_port.add_argument("--repos", nargs="+", required=True, help="List of repository directories (read-only)")
    p_port.add_argument("--output", "-o", required=True, help="Output portal HTML path")
    p_port.add_argument("--anatomies-dir", help="Directory for per-repo standalone anatomy HTMLs")
    p_port.add_argument("--exclude", help="Comma-separated extra directory names to exclude")
    p_port.add_argument("--use-llm", action="store_true", help="Enable multi-pass LLM summarization")
    p_port.add_argument("--offline", action="store_true", help="Force offline static-AST DeepWiki synthesis")
    p_port.add_argument("--base-url", help="OpenAI-compatible base URL")
    p_port.add_argument("--api-key", help="API key")
    p_port.add_argument("--model", help="Comma-separated model chain")
    p_port.add_argument("--cache-dir", help="Disk cache directory for resumable LLM summaries")
    p_port.add_argument("--max-tokens-budget", type=int, help="Hard token budget cap")
    p_port.set_defaults(func=cmd_portal)

    # browse
    p_browse = sub.add_parser("browse", help="Generate zero-CDN interactive Vercel-styled Dataset & Eval Browser HTML")
    p_browse.add_argument("--input", "-i", required=True, help="Input verified distilled JSONL path")
    p_browse.add_argument("--output", "-o", required=True, help="Output single-file HTML path")
    p_browse.add_argument("--title", help="Optional custom page title")
    p_browse.set_defaults(func=cmd_browse)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
