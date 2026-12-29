"""Module A.3: HuggingFace / ShareGPT / ChatML / Alpaca Dataset Exporter.

Turns verified, judged distilled JSONL assets into ready-to-train datasets:
- Stratified deterministic train/val splits by category.
- Formats: `sharegpt`, `chatml`, `alpaca`, `hf` (canonical rich schema).
- Supports `<think>...</think>` reasoning formatting for Qwen/DeepSeek-R1 style distillation.
- Auto-generates LLaMA-Factory `dataset_info.json` and a HuggingFace `DATASET_CARD.md`.
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from .judge import DistilledRecord, load_distilled_jsonl

DEFAULT_SYSTEM_PROMPT = (
    "You are an expert Python algorithm and systems engineer. Reason carefully step-by-step "
    "about invariants, complexity, and edge cases before providing clean, typed Python 3 code."
)


def format_assistant_output(record: DistilledRecord, *, reasoning_tags: bool = True) -> str:
    reasoning = record.reasoning.strip()
    code = record.code.strip()
    if reasoning_tags:
        return f"<think>\n{reasoning}\n</think>\n\n```python\n{code}\n```"
    return f"### Reasoning\n\n{reasoning}\n\n### Solution\n\n```python\n{code}\n```"


def format_user_prompt(record: DistilledRecord) -> str:
    parts = [f"### {record.title}", "", record.prompt.strip()]
    if record.entrypoint:
        parts.append(f"\nImplement the entrypoint `{record.entrypoint}` in Python 3 (standard library only).")
    if record.reference_complexity:
        parts.append(f"Target complexity: {record.reference_complexity}.")
    return "\n".join(parts)


def convert_record(
    record: DistilledRecord,
    *,
    fmt: str = "sharegpt",
    reasoning_tags: bool = True,
    system_prompt: str = DEFAULT_SYSTEM_PROMPT,
) -> dict[str, Any]:
    user_msg = format_user_prompt(record)
    assistant_msg = format_assistant_output(record, reasoning_tags=reasoning_tags)

    if fmt == "sharegpt":
        return {
            "id": record.record_id,
            "conversations": [
                {"from": "system", "value": system_prompt},
                {"from": "human", "value": user_msg},
                {"from": "gpt", "value": assistant_msg},
            ],
            "metadata": {
                "task_id": record.task_id,
                "category": record.category,
                "difficulty": record.difficulty,
                "overall_score": record.scores.get("overall", 0.0),
                "verified": bool(record.verification.get("passed", False)),
            },
        }
    if fmt == "chatml":
        return {
            "id": record.record_id,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_msg},
                {"role": "assistant", "content": assistant_msg},
            ],
            "metadata": {
                "task_id": record.task_id,
                "category": record.category,
                "difficulty": record.difficulty,
                "overall_score": record.scores.get("overall", 0.0),
                "verified": bool(record.verification.get("passed", False)),
            },
        }
    if fmt == "alpaca":
        return {
            "instruction": user_msg,
            "input": "",
            "output": assistant_msg,
            "system": system_prompt,
        }
    if fmt == "hf":
        return {
            "id": record.record_id,
            "task_id": record.task_id,
            "category": record.category,
            "difficulty": record.difficulty,
            "title": record.title,
            "prompt": user_msg,
            "reasoning": record.reasoning,
            "code": record.code,
            "response": assistant_msg,
            "overall_score": record.scores.get("overall", 0.0),
            "tests_passed": record.verification.get("tests_passed", 0),
            "tests_total": record.verification.get("tests_total", 0),
            "tags": record.tags,
        }
    raise ValueError(f"Unsupported export format '{fmt}'. Expected sharegpt|chatml|alpaca|hf.")


def stratified_split(
    records: list[DistilledRecord],
    *,
    val_ratio: float = 0.15,
    seed: int = 42,
) -> tuple[list[DistilledRecord], list[DistilledRecord]]:
    """Deterministic stratified train/validation split by category."""
    if not records:
        return [], []
    if val_ratio <= 0.0 or len(records) < 2:
        return list(records), []

    by_cat: dict[str, list[DistilledRecord]] = defaultdict(list)
    for rec in records:
        by_cat[rec.category].append(rec)

    train: list[DistilledRecord] = []
    val: list[DistilledRecord] = []
    for cat in sorted(by_cat.keys()):
        bucket = sorted(
            by_cat[cat],
            key=lambda r: hashlib.sha256(f"{seed}:{r.record_id}".encode("utf-8")).hexdigest(),
        )
        n_val = max(1, int(round(len(bucket) * val_ratio))) if len(bucket) >= 3 else 0
        val.extend(bucket[:n_val])
        train.extend(bucket[n_val:])

    if not val and len(train) >= 2:
        val.append(train.pop())
    return train, val


def _write_jsonl(rows: list[dict[str, Any]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def export_dataset(
    input_path: Path,
    output_dir: Path,
    *,
    fmt: str = "sharegpt",
    val_ratio: float = 0.15,
    reasoning_tags: bool = True,
    dataset_name: str = "distill_forge_coding_cot",
    seed: int = 42,
) -> dict[str, Any]:
    """Export a distilled JSONL dataset into train/val splits + LLaMA-Factory metadata."""
    records = load_distilled_jsonl(input_path)
    train_recs, val_recs = stratified_split(records, val_ratio=val_ratio, seed=seed)

    output_dir.mkdir(parents=True, exist_ok=True)
    train_file = output_dir / f"{dataset_name}_{fmt}_train.jsonl"
    val_file = output_dir / f"{dataset_name}_{fmt}_val.jsonl"
    all_file = output_dir / f"{dataset_name}_{fmt}_all.jsonl"

    train_rows = [convert_record(r, fmt=fmt, reasoning_tags=reasoning_tags) for r in train_recs]
    val_rows = [convert_record(r, fmt=fmt, reasoning_tags=reasoning_tags) for r in val_recs]
    all_rows = [convert_record(r, fmt=fmt, reasoning_tags=reasoning_tags) for r in records]

    _write_jsonl(train_rows, train_file)
    _write_jsonl(val_rows, val_file)
    _write_jsonl(all_rows, all_file)

    # LLaMA-Factory compatible dataset_info.json
    if fmt == "sharegpt":
        info_entry = {
            "file_name": all_file.name,
            "formatting": "sharegpt",
            "columns": {"messages": "conversations"},
            "tags": {
                "role_tag": "from",
                "content_tag": "value",
                "user_tag": "human",
                "assistant_tag": "gpt",
                "system_tag": "system",
            },
        }
    elif fmt == "chatml":
        info_entry = {
            "file_name": all_file.name,
            "formatting": "sharegpt",
            "columns": {"messages": "messages"},
            "tags": {
                "role_tag": "role",
                "content_tag": "content",
                "user_tag": "user",
                "assistant_tag": "assistant",
                "system_tag": "system",
            },
        }
    else:
        info_entry = {
            "file_name": all_file.name,
            "formatting": "alpaca",
            "columns": {
                "prompt": "instruction" if fmt == "alpaca" else "prompt",
                "query": "input" if fmt == "alpaca" else "",
                "response": "output" if fmt == "alpaca" else "response",
            },
        }

    dataset_info_path = output_dir / "dataset_info.json"
    dataset_info_path.write_text(
        json.dumps({dataset_name: info_entry}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    cats = Counter(r.category for r in records)
    diffs = Counter(r.difficulty for r in records)
    avg_score = round(
        sum(float(r.scores.get("overall", 0.0)) for r in records) / max(1, len(records)),
        3,
    )
    verified_count = sum(1 for r in records if r.verification.get("passed"))

    card_lines = [
        f"# Dataset Card: `{dataset_name}`",
        "",
        f"- **Format**: `{fmt}` (`reasoning_tags={reasoning_tags}`)",
        f"- **Total Samples**: {len(records)} (Train: {len(train_recs)}, Val: {len(val_recs)})",
        f"- **Execution-Verified**: {verified_count}/{len(records)} (100% sandbox AST+unit-test verified)"
        if verified_count == len(records) and records
        else f"- **Execution-Verified**: {verified_count}/{len(records)}",
        f"- **Mean Judge Score**: {avg_score} / 10.0",
        "",
        "## Category Breakdown",
        "",
        "| Category | Count |",
        "| --- | ---: |",
    ]
    for cat, cnt in sorted(cats.items()):
        card_lines.append(f"| {cat} | {cnt} |")
    card_lines.extend(
        [
            "",
            "## Difficulty Breakdown",
            "",
            "| Difficulty | Count |",
            "| --- | ---: |",
        ]
    )
    for diff, cnt in sorted(diffs.items()):
        card_lines.append(f"| {diff} | {cnt} |")

    card_path = output_dir / "DATASET_CARD.md"
    card_path.write_text("\n".join(card_lines) + "\n", encoding="utf-8")

    return {
        "total": len(records),
        "train": len(train_recs),
        "val": len(val_recs),
        "avg_score": avg_score,
        "verified": verified_count,
        "train_file": str(train_file),
        "val_file": str(val_file),
        "all_file": str(all_file),
        "dataset_info": str(dataset_info_path),
        "dataset_card": str(card_path),
    }
