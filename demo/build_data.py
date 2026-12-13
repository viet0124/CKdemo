"""Inspect real report CSVs/logs and package lightweight demo/data/samples.jsonl & pinned.json.

Usage:
  # 1) Inspect real schema (handles 0-byte CSVs safely):
  python demo/build_data.py --inspect --report-dir local/result/report

  # 2) Build demo/data/samples.jsonl + demo/data/pinned.json from predictions.jsonl (file or dir):
  python demo/build_data.py --predictions local/result/report/predictions.jsonl --out-dir demo/data
"""

from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any

import pandas as pd


def inspect_report_dir(report_dir: Path) -> str:
    """Print columns and first 3 rows for every CSV in report_dir (safe for 0-byte CSVs)."""
    lines: list[str] = [f"=== Inspecting {report_dir} ==="]
    csv_files = sorted(report_dir.rglob("*.csv")) if report_dir.exists() else []
    if not csv_files:
        lines.append(f"No CSV files found under {report_dir}")
        return "\n".join(lines)
    for csv_path in csv_files:
        rel = csv_path.relative_to(report_dir)
        if csv_path.stat().st_size == 0:
            lines.append(f"\n--- {rel} (EMPTY 0 bytes) ---")
            continue
        try:
            df = pd.read_csv(csv_path)
        except pd.errors.EmptyDataError:
            lines.append(f"\n--- {rel} (EMPTY) ---")
            continue
        lines.append(f"\n--- {rel} (rows={len(df)}) ---")
        lines.append(f"columns: {list(df.columns)}")
        lines.append(df.head(3).to_string(index=False))
    return "\n".join(lines)


def _normalize_model_label(model_name: str) -> str:
    """Normalize 'Qwen2.5-3B' or 'Qwen/Qwen2.5-14B' -> '3B' / '14B' when possible."""
    m = re.search(r"(\d+(?:\.\d+)?B)\b", model_name, flags=re.IGNORECASE)
    return m.group(1).upper() if m else model_name


def _load_manual_error_categories(error_review_csv: Path | None) -> dict[tuple[str, str, str], str]:
    """Load manually annotated error categories from error_review.csv if present."""
    if not error_review_csv or not error_review_csv.is_file() or error_review_csv.stat().st_size == 0:
        return {}
    try:
        df = pd.read_csv(error_review_csv)
    except pd.errors.EmptyDataError:
        return {}
    mapping: dict[tuple[str, str, str], str] = {}
    if not {"bench", "model", "id", "manual_category"}.issubset(df.columns):
        return mapping
    for _, row in df.iterrows():
        cat = str(row.get("manual_category", "")).strip()
        if cat and cat.lower() != "nan":
            key = (str(row["bench"]).lower(), _normalize_model_label(str(row["model"])), str(row["id"]))
            mapping[key] = cat
    return mapping


def pair_prediction_records(
    records: list[dict[str, Any]],
    manual_categories: dict[tuple[str, str, str], str] | None = None,
) -> list[dict[str, Any]]:
    """Pair per-method (standard, cot) prediction logs into side-by-side sample dicts.

    Supports both internal runner schema (`bench`/`method`/`raw`/`answer`) and minimal team schema
    (`dataset`/`mode`/`output`/`id`/`prompt`).
    """
    manual_categories = manual_categories or {}
    grouped: dict[tuple[str, str, str], dict[str, dict[str, Any]]] = defaultdict(dict)
    for rec in records:
        bench = str(rec.get("bench") or rec.get("benchmark") or rec.get("dataset") or "unknown").lower()
        model = _normalize_model_label(str(rec.get("model") or "unknown"))
        sample_id = str(rec.get("sample_id") or rec.get("id") or "")
        method = str(rec.get("method") or rec.get("mode") or "").lower()
        if sample_id and method in ("standard", "cot"):
            grouped[(bench, model, sample_id)][method] = rec

    paired: list[dict[str, Any]] = []
    for (bench, model, sample_id), pair in sorted(grouped.items()):
        std = pair.get("standard", {})
        cot = pair.get("cot", {})
        base = cot or std
        err_type = manual_categories.get((bench, model, sample_id)) or str(base.get("error_type", ""))
        paired.append(
            {
                "sample_id": sample_id,
                "bench": bench,
                "model": model,
                "question": base.get("question", ""),
                "gold": str(base.get("gold", "")),
                "options": base.get("options") or {},
                "length": int(base.get("length", 0) or 0),
                "std_raw": std.get("raw", std.get("output", std.get("std_raw", ""))),
                "std_pred": std.get("pred", std.get("answer", std.get("std_pred"))),
                "std_correct": bool(std.get("correct", std.get("std_correct", False))),
                "std_status": str(std.get("status", std.get("std_status", ""))),
                "std_truncated": bool(std.get("truncated", std.get("std_truncated", False))),
                "cot_raw": cot.get("raw", cot.get("output", cot.get("cot_raw", ""))),
                "cot_pred": cot.get("pred", cot.get("answer", cot.get("cot_pred"))),
                "cot_correct": bool(cot.get("correct", cot.get("cot_correct", False))),
                "cot_status": str(cot.get("status", cot.get("cot_status", ""))),
                "cot_truncated": bool(cot.get("truncated", cot.get("cot_truncated", False))),
                "error_type": err_type,
            }
        )
    return paired


def build_demo_files(
    predictions_source: Path,
    out_dir: Path,
    max_per_group: int = 0,
    error_review_csv: Path | None = None,
) -> tuple[Path, Path]:
    """Read raw JSONL predictions (single file or dir) and export demo/data/samples.jsonl & pinned.json.

    Setting `max_per_group=0` (default) keeps ALL paired samples so instructors can inspect any sample.
    """
    jsonl_files = [predictions_source] if predictions_source.is_file() else sorted(predictions_source.rglob("*.jsonl"))
    raw_records: list[dict[str, Any]] = []
    for p in jsonl_files:
        for line in p.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line:
                raw_records.append(json.loads(line))

    if error_review_csv is None and predictions_source.is_file():
        candidate = predictions_source.parent / "error_review.csv"
        if candidate.is_file():
            error_review_csv = candidate
    manual_cats = _load_manual_error_categories(error_review_csv)
    paired = pair_prediction_records(raw_records, manual_categories=manual_cats)

    buckets: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in paired:
        buckets[(row["bench"], row["model"])].append(row)

    selected: list[dict[str, Any]] = []
    for key in sorted(buckets):
        rows = buckets[key]
        rows.sort(
            key=lambda r: (
                not (r["cot_correct"] and not r["std_correct"]),
                not (r["std_correct"] and not r["cot_correct"]),
                not (r["std_truncated"] or r["cot_truncated"]),
                r["sample_id"],
            )
        )
        selected.extend(rows if max_per_group <= 0 else rows[:max_per_group])

    out_dir.mkdir(parents=True, exist_ok=True)
    samples_path = out_dir / "samples.jsonl"
    samples_path.write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in selected) + ("\n" if selected else ""),
        encoding="utf-8",
    )

    pinned_path = out_dir / "pinned.json"
    if not pinned_path.exists():
        pinned_stub = {
            "is_mock": False,
            "manual_error_annotation_n": len(manual_cats),
            "tab2_pinned": [],
            "tab3_pinned": [],
        }
        pinned_path.write_text(json.dumps(pinned_stub, indent=2, ensure_ascii=False), encoding="utf-8")
    return samples_path, pinned_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect real report CSVs or build lightweight demo data.")
    parser.add_argument("--inspect", action="store_true", help="Print columns and head(3) of CSVs in --report-dir.")
    parser.add_argument("--report-dir", type=Path, default=Path("team_report/report"))
    parser.add_argument("--predictions", type=Path, default=Path("team_report/report/predictions.jsonl"))
    parser.add_argument("--out-dir", type=Path, default=Path("demo/data"))
    parser.add_argument("--max-per-group", type=int, default=0, help="0 = keep all paired samples.")
    args = parser.parse_args()

    if args.inspect:
        print(inspect_report_dir(args.report_dir))
        return

    if not args.predictions.exists():
        raise SystemExit(f"Predictions path not found: {args.predictions}")
    samples_path, pinned_path = build_demo_files(args.predictions, args.out_dir, args.max_per_group)
    print(f"Built:\n- {samples_path}\n- {pinned_path}")


if __name__ == "__main__":
    main()
