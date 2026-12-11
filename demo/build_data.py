"""Inspect real report CSVs/logs and package lightweight demo/data/samples.jsonl & pinned.json.

Usage:
  # 1) Inspect real schema (columns + first 3 rows) right after copying team_report/:
  python demo/build_data.py --inspect --report-dir team_report/report

  # 2) Build demo/data/samples.jsonl + demo/data/pinned.json from raw prediction JSONLs:
  python demo/build_data.py --predictions-dir team_report/predictions --out-dir demo/data
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path
from typing import Any

import pandas as pd


def inspect_report_dir(report_dir: Path) -> str:
    """Print columns and first 3 rows for every CSV in report_dir."""
    lines: list[str] = [f"=== Inspecting {report_dir} ==="]
    csv_files = sorted(report_dir.rglob("*.csv")) if report_dir.exists() else []
    if not csv_files:
        lines.append(f"No CSV files found under {report_dir}")
        return "\n".join(lines)
    for csv_path in csv_files:
        df = pd.read_csv(csv_path)
        lines.append(f"\n--- {csv_path.relative_to(report_dir)} (rows={len(df)}) ---")
        lines.append(f"columns: {list(df.columns)}")
        lines.append(df.head(3).to_string(index=False))
    return "\n".join(lines)


def _normalize_model_label(model_name: str) -> str:
    """Normalize 'Qwen2.5-3B' or 'Qwen/Qwen2.5-14B' -> '3B' / '14B' when possible."""
    import re
    m = re.search(r"(\d+(?:\.\d+)?B)\b", model_name, flags=re.IGNORECASE)
    return m.group(1).upper() if m else model_name


def pair_prediction_records(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Pair per-method (standard, cot) prediction logs into side-by-side sample dicts.

    Supports both internal runner schema (`bench`/`method`/`raw`) and minimal team schema
    (`dataset`/`mode`/`output`/`id`/`prompt`).
    """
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
                "error_type": str(base.get("error_type", "")),
            }
        )
    return paired


def build_demo_files(predictions_dir: Path, out_dir: Path, max_per_group: int = 120) -> tuple[Path, Path]:
    """Read raw JSONL predictions and export compact demo/data/samples.jsonl & pinned.json."""
    raw_records: list[dict[str, Any]] = []
    for p in sorted(predictions_dir.rglob("*.jsonl")):
        for line in p.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line:
                raw_records.append(json.loads(line))

    paired = pair_prediction_records(raw_records)
    # Keep up to max_per_group samples per (bench, model), prioritizing disagreements first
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
        selected.extend(rows[:max_per_group])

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
            "manual_error_annotation_n": 0,
            "tab2_pinned": [],
            "tab3_pinned": [],
        }
        pinned_path.write_text(json.dumps(pinned_stub, indent=2, ensure_ascii=False), encoding="utf-8")
    return samples_path, pinned_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect real report CSVs or build lightweight demo data.")
    parser.add_argument("--inspect", action="store_true", help="Print columns and head(3) of CSVs in --report-dir.")
    parser.add_argument("--report-dir", type=Path, default=Path("team_report/report"))
    parser.add_argument("--predictions-dir", type=Path, default=Path("team_report/predictions"))
    parser.add_argument("--out-dir", type=Path, default=Path("demo/data"))
    parser.add_argument("--max-per-group", type=int, default=120)
    args = parser.parse_args()

    if args.inspect:
        print(inspect_report_dir(args.report_dir))
        return

    if not args.predictions_dir.exists():
        raise SystemExit(f"Predictions directory not found: {args.predictions_dir}")
    samples_path, pinned_path = build_demo_files(args.predictions_dir, args.out_dir, args.max_per_group)
    print(f"Built:\n- {samples_path}\n- {pinned_path}")


if __name__ == "__main__":
    main()
