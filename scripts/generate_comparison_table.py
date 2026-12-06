"""Generate Markdown & CSV comparison tables between Wei et al. (2022) and reproduced results."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any


def _fmt(val: float | int | None, signed: bool = False) -> str:
    if val is None:
        return "TBD"
    if isinstance(val, int):
        return str(val)
    return f"{val:+.1f}" if signed else f"{val:.1f}"


def build_comparison_rows(original: dict[str, Any], reproduced: dict[str, Any]) -> list[dict[str, Any]]:
    """Build structured comparison rows across all benchmarks in `original`."""
    orig_benchmarks = original.get("benchmarks", {})
    repro_benchmarks = reproduced.get("benchmarks", {})
    rows: list[dict[str, Any]] = []

    for name, o_data in orig_benchmarks.items():
        r_data = repro_benchmarks.get(name, {})
        o_std = o_data.get("standard")
        o_cot = o_data.get("cot")
        o_gain = round(o_cot - o_std, 2) if (o_std is not None and o_cot is not None) else None

        r_std = r_data.get("standard")
        r_cot = r_data.get("cot")
        r_gain = round(r_cot - r_std, 2) if (r_std is not None and r_cot is not None) else None
        gap_cot = round(r_cot - o_cot, 2) if (r_cot is not None and o_cot is not None) else None

        rows.append(
            {
                "category": o_data.get("category", "General"),
                "benchmark": name,
                "owner": r_data.get("owner", "-"),
                "n_eval_repro": r_data.get("n_eval"),
                "orig_standard": o_std,
                "orig_cot": o_cot,
                "orig_gain": o_gain,
                "repro_standard": r_std,
                "repro_cot": r_cot,
                "repro_gain": r_gain,
                "gap_cot_vs_paper": gap_cot,
            }
        )
    return rows


def render_markdown_tables(original: dict[str, Any], reproduced: dict[str, Any]) -> str:
    """Render comparison tables in GitHub-Flavored Markdown for easy copy into IMRaD report."""
    rows = build_comparison_rows(original, reproduced)
    ref_model = original.get("reference_model", "Paper Ref")
    repro_model = reproduced.get("model", "TBD-Model")

    lines = [
        "# Bảng đối chiếu Kết quả Bài báo Gốc vs Tái lập",
        "",
        f"- **Mô hình tham chiếu (Bài báo gốc):** {ref_model}",
        f"- **Mô hình tái lập (Nhóm):** {repro_model}",
        "",
        "| Nhóm bài toán | Benchmark | Phụ trách | N (nhóm) | Gốc Std (%) | Gốc CoT (%) | Δ_CoT Gốc | Nhóm Std (%) | Nhóm CoT (%) | Δ_CoT Nhóm | Chênh lệch CoT (Nhóm − Gốc) |",
        "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for r in rows:
        lines.append(
            "| {cat} | {bm} | {own} | {n} | {os} | {oc} | {og} | {rs} | {rc} | {rg} | {gap} |".format(
                cat=r["category"],
                bm=r["benchmark"],
                own=r["owner"],
                n=_fmt(r["n_eval_repro"]),
                os=_fmt(r["orig_standard"]),
                oc=_fmt(r["orig_cot"]),
                og=_fmt(r["orig_gain"], signed=True),
                rs=_fmt(r["repro_standard"]),
                rc=_fmt(r["repro_cot"]),
                rg=_fmt(r["repro_gain"], signed=True),
                gap=_fmt(r["gap_cot_vs_paper"], signed=True),
            )
        )
    return "\n".join(lines) + "\n"


def write_outputs(original_path: Path, reproduced_path: Path, out_dir: Path) -> tuple[Path, Path]:
    original = json.loads(original_path.read_text(encoding="utf-8"))
    reproduced = json.loads(reproduced_path.read_text(encoding="utf-8"))
    rows = build_comparison_rows(original, reproduced)
    md = render_markdown_tables(original, reproduced)

    out_dir.mkdir(parents=True, exist_ok=True)
    md_path = out_dir / "comparison_summary.md"
    csv_path = out_dir / "comparison_summary.csv"

    md_path.write_text(md, encoding="utf-8")
    if rows:
        with csv_path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
    return md_path, csv_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate CoT original-vs-reproduced comparison tables.")
    parser.add_argument("--original", type=Path, default=Path("results/original_paper_metrics.json"))
    parser.add_argument("--reproduced", type=Path, default=Path("results/reproduced_metrics.json"))
    parser.add_argument("--out-dir", type=Path, default=Path("results/tables"))
    args = parser.parse_args()

    md_path, csv_path = write_outputs(args.original, args.reproduced, args.out_dir)
    print(f"Generated:\n- {md_path}\n- {csv_path}")


if __name__ == "__main__":
    main()
