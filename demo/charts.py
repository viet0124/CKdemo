"""Projector-friendly log-scale scaling charts (Interactive Altair + Matplotlib fallback).

Key readability guarantees:
- Visual separation between measured Qwen2.5 Base (0.5B–14B) and PaLM reference (8B–540B).
- Dynamic non-overlapping labels: higher curve labeled ABOVE, lower curve labeled BELOW.
- Interactive hover tooltips (Model, Family, Method, Accuracy, n/planned, 95% CI) in Altair.
- Legend placed outside below x-axis so it never occludes data points.
"""

from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

# Verified reference curves from Wei et al. (2022) Tables 2, 4, 5 (PaLM 8B, 62B, 540B)
PALM_REFERENCE = {
    "gsm8k": {
        "x": [8.0, 62.0, 540.0],
        "standard": [4.9, 9.6, 17.9],
        "cot": [4.1, 29.9, 56.9],
        "source": "PaLM (Table 2, Wei et al. 2022)",
    },
    "commonsenseqa": {
        "x": [8.0, 62.0, 540.0],
        "standard": [19.8, 65.4, 78.1],
        "cot": [24.9, 68.1, 79.9],
        "source": "PaLM (Table 4, Wei et al. 2022)",
    },
    "coin_flip": {
        "x": [8.0, 62.0, 540.0],
        "standard": [60.0, 91.4, 98.1],
        "cot": [74.4, 96.8, 100.0],
        "source": "PaLM In-domain 2-step (Table 5)",
    },
    "last_letter": {
        "x": [8.0, 62.0, 540.0],
        "standard": [2.6, 6.8, 7.6],
        "cot": [18.8, 85.0, 99.4],
        "source": "PaLM In-domain 2-word (Table 5)",
    },
}

COLOR_STD = "#334155"        # Dark slate charcoal
COLOR_COT = "#6D28D9"        # Rich deep plum/violet
COLOR_PALM_STD = "#94A3B8"   # Muted slate dashed
COLOR_PALM_COT = "#38BDF8"   # Soft sky dashed


def _parse_params_b(series: pd.Series) -> pd.Series:
    return series.astype(str).str.upper().str.replace("B", "", regex=False).astype(float)


def compute_label_offset(y: float, other_y: float | None) -> int:
    """Place the higher curve's label above (+10pt) and the lower curve's label below (-16pt)."""
    if other_y is None:
        return 10
    return 10 if y >= other_y else -16


def _prepare_chart_rows(accuracy_df: pd.DataFrame, bench: str, show_palm_ref: bool) -> tuple[pd.DataFrame, list[float]]:
    """Build unified DataFrame for Qwen measured series and optional PaLM reference series."""
    sub = accuracy_df[accuracy_df["bench"].astype(str).str.lower() == bench.lower()].copy()
    if not sub.empty and "params_b" not in sub.columns and "model" in sub.columns:
        sub["params_b"] = _parse_params_b(sub["model"])

    records: list[dict] = []
    qwen_ticks: set[float] = set()

    if not sub.empty:
        std_map = {
            float(r["params_b"]): float(r["accuracy"])
            for _, r in sub[sub["method"].astype(str).str.lower() == "standard"].iterrows()
        }
        cot_map = {
            float(r["params_b"]): float(r["accuracy"])
            for _, r in sub[sub["method"].astype(str).str.lower() == "cot"].iterrows()
        }
        for _, r in sub.iterrows():
            px = float(r["params_b"])
            py = float(r["accuracy"])
            qwen_ticks.add(px)
            m_low = str(r["method"]).lower()
            other_y = cot_map.get(px) if m_low == "standard" else std_map.get(px)
            n_val = int(r["n"]) if "n" in r and pd.notna(r["n"]) else 0
            plan = int(r["planned"]) if "planned" in r and pd.notna(r["planned"]) else n_val
            complete = bool(r["complete"]) if "complete" in r and pd.notna(r["complete"]) else True
            lo = r.get("lo", r.get("ci_low", None))
            hi = r.get("hi", r.get("ci_high", None))
            ci_str = f"[{float(lo):.1f}%, {float(hi):.1f}%]" if (pd.notna(lo) and pd.notna(hi)) else "—"
            records.append(
                {
                    "params_b": px,
                    "model_label": f"Qwen2.5-{r['model']} (4-bit NF4)",
                    "family": "Thực nghiệm nhóm (Qwen2.5 Base)",
                    "series": "Qwen2.5 Base — Standard" if m_low == "standard" else "Qwen2.5 Base — CoT",
                    "method": "Standard" if m_low == "standard" else "CoT",
                    "accuracy": round(py, 2),
                    "label_text": f"{py:.1f}%" + ("" if complete else "*"),
                    "label_pos": "above" if compute_label_offset(py, other_y) > 0 else "below",
                    "progress": f"{n_val}/{plan}",
                    "ci_95": ci_str,
                    "is_ref": False,
                }
            )

    ref_ticks: set[float] = set()
    if show_palm_ref and bench.lower() in PALM_REFERENCE:
        ref = PALM_REFERENCE[bench.lower()]
        for px, s_acc, c_acc in zip(ref["x"], ref["standard"], ref["cot"]):
            ref_ticks.add(float(px))
            for series_name, m_name, acc_v in [
                ("PaLM gốc — Standard", "Standard", s_acc),
                ("PaLM gốc — CoT", "CoT", c_acc),
            ]:
                records.append(
                    {
                        "params_b": float(px),
                        "model_label": f"PaLM {int(px)}B (Full precision)",
                        "family": ref["source"],
                        "series": series_name,
                        "method": m_name,
                        "accuracy": float(acc_v),
                        "label_text": "",
                        "label_pos": "above",
                        "progress": "Bài báo gốc",
                        "ci_95": "—",
                        "is_ref": True,
                    }
                )

    all_ticks = sorted(qwen_ticks | ref_ticks) or [0.5, 3.0, 14.0]
    return pd.DataFrame(records), all_ticks


def build_interactive_scaling_chart(
    accuracy_df: pd.DataFrame,
    bench: str,
    show_palm_ref: bool = True,
    is_mock: bool = False,
):
    """Build an interactive Altair log-scale chart with rich tooltips & clear Qwen/PaLM separation."""
    import altair as alt

    plot_df, ticks = _prepare_chart_rows(accuracy_df, bench, show_palm_ref=show_palm_ref)
    if plot_df.empty:
        return None

    x_max = 750.0 if show_palm_ref else max(22.0, max(ticks) * 1.5)
    x_scale = alt.Scale(type="log", domain=[0.38, x_max], nice=False)
    y_scale = alt.Scale(domain=[-6, 112])

    series_domain = [
        "Qwen2.5 Base — Standard",
        "Qwen2.5 Base — CoT",
        "PaLM gốc — Standard",
        "PaLM gốc — CoT",
    ]
    series_colors = [COLOR_STD, COLOR_COT, COLOR_PALM_STD, COLOR_PALM_COT]
    series_dash = [[1, 0], [1, 0], [5, 4], [5, 4]]

    x_axis = alt.Axis(
        values=ticks,
        labelExpr="datum.value + 'B'",
        labelOverlap=True,
        title="Kích thước mô hình — Số tham số (thang log)",
        labelFontSize=11,
        titleFontSize=11.5,
        grid=True,
        gridDash=[2, 3],
        gridColor="#E2E8F0",
    )
    y_axis = alt.Axis(
        title="Accuracy (%)",
        labelFontSize=11,
        titleFontSize=11.5,
        grid=True,
        gridDash=[2, 3],
        gridColor="#E2E8F0",
    )

    color_enc = alt.Color(
        "series:N",
        scale=alt.Scale(domain=series_domain, range=series_colors),
        legend=alt.Legend(title=None, orient="bottom", columns=2, labelFontSize=11, symbolStrokeWidth=2.5),
    )
    dash_enc = alt.StrokeDash(
        "series:N",
        scale=alt.Scale(domain=series_domain, range=series_dash),
        legend=None,
    )

    layers = []

    # Subtle shaded reference region for PaLM (>= 22B) to visually separate families
    if show_palm_ref and bench.lower() in PALM_REFERENCE:
        zone_df = pd.DataFrame([{"x1": 22.0, "x2": x_max, "y1": -6, "y2": 112}])
        zone_bg = (
            alt.Chart(zone_df)
            .mark_rect(color="#F0F9FF", opacity=0.55)
            .encode(x=alt.X("x1:Q", scale=x_scale), x2="x2:Q", y=alt.Y("y1:Q", scale=y_scale), y2="y2:Q")
        )
        zone_lbl = (
            alt.Chart(pd.DataFrame([
                {"x": 2.2, "y": 107.5, "txt": "Thực nghiệm nhóm (Qwen2.5 Base · 4-bit NF4)"},
                {"x": 140.0, "y": 107.5, "txt": "Tham chiếu bài gốc (PaLM)"},
            ]))
            .mark_text(fontSize=9.5, fontStyle="italic", color="#64748B")
            .encode(x=alt.X("x:Q", scale=x_scale), y=alt.Y("y:Q", scale=y_scale), text="txt:N")
        )
        layers.extend([zone_bg, zone_lbl])

    tooltip_fields = [
        alt.Tooltip("model_label:N", title="Mô hình"),
        alt.Tooltip("method:N", title="Phương pháp"),
        alt.Tooltip("accuracy:Q", title="Accuracy (%)", format=".1f"),
        alt.Tooltip("progress:N", title="Tiến độ (n/plan)"),
        alt.Tooltip("ci_95:N", title="95% CI"),
        alt.Tooltip("family:N", title="Nguồn"),
    ]

    lines = (
        alt.Chart(plot_df)
        .mark_line(strokeWidth=2.5)
        .encode(
            x=alt.X("params_b:Q", scale=x_scale, axis=x_axis),
            y=alt.Y("accuracy:Q", scale=y_scale, axis=y_axis),
            color=color_enc,
            strokeDash=dash_enc,
            opacity=alt.condition(alt.datum.is_ref, alt.value(0.72), alt.value(1.0)),
        )
    )

    points = (
        alt.Chart(plot_df)
        .mark_point(filled=True, size=85)
        .encode(
            x=alt.X("params_b:Q", scale=x_scale),
            y=alt.Y("accuracy:Q", scale=y_scale),
            color=color_enc,
            shape=alt.Shape(
                "series:N",
                scale=alt.Scale(domain=series_domain, range=["circle", "square", "triangle-up", "diamond"]),
                legend=None,
            ),
            opacity=alt.condition(alt.datum.is_ref, alt.value(0.8), alt.value(1.0)),
            tooltip=tooltip_fields,
        )
    )

    # Dynamic non-overlapping value labels for measured Qwen points
    qwen_only = plot_df[~plot_df["is_ref"]]
    lbl_above = (
        alt.Chart(qwen_only[qwen_only["label_pos"] == "above"])
        .mark_text(dy=-13, fontSize=11, fontWeight="bold")
        .encode(
            x=alt.X("params_b:Q", scale=x_scale),
            y=alt.Y("accuracy:Q", scale=y_scale),
            text="label_text:N",
            color=color_enc,
        )
    )
    lbl_below = (
        alt.Chart(qwen_only[qwen_only["label_pos"] == "below"])
        .mark_text(dy=16, fontSize=11, fontWeight="bold")
        .encode(
            x=alt.X("params_b:Q", scale=x_scale),
            y=alt.Y("accuracy:Q", scale=y_scale),
            text="label_text:N",
            color=color_enc,
        )
    )

    layers.extend([lines, points, lbl_above, lbl_below])

    if is_mock:
        wm = (
            alt.Chart(pd.DataFrame([{"x": 12.0, "y": 50, "txt": "MOCK DATA — KHÔNG DÙNG BẢO VỆ"}]))
            .mark_text(fontSize=20, fontWeight="bold", color="#DC2626", opacity=0.22, angle=346)
            .encode(x=alt.X("x:Q", scale=x_scale), y=alt.Y("y:Q", scale=y_scale), text="txt:N")
        )
        layers.append(wm)

    title_prefix = "[MOCK] " if is_mock else ""
    chart = (
        alt.layer(*layers)
        .properties(
            height=345,
            title=alt.TitleParams(
                text=f"{title_prefix}Scaling trên {bench.upper()} — Standard vs Chain-of-Thought",
                subtitle="Di chuột vào điểm để xem chi tiết n/planned & 95% CI · Qwen2.5 Base (4-bit NF4) khác họ PaLM — chỉ so xu hướng",
                fontSize=14,
                subtitleFontSize=10.5,
                subtitleColor="#64748B",
                anchor="start",
            ),
        )
        .configure_view(strokeWidth=0)
        .configure_axis(domainColor="#CBD5E1", tickColor="#CBD5E1")
    )
    return chart


def _put_label(ax, x: float, y: float, other_y: float | None, text: str, color: str) -> None:
    dy = compute_label_offset(y, other_y)
    if y > 93 and dy > 0:
        dy = -16
    elif y < 8 and dy < 0:
        dy = 10
    ax.annotate(
        text,
        (x, y),
        textcoords="offset points",
        xytext=(0, dy),
        ha="center",
        fontsize=9,
        color=color,
        fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.16", facecolor="#FFFFFF", edgecolor="none", alpha=0.85),
    )


def plot_scaling_chart(
    accuracy_df: pd.DataFrame,
    bench: str,
    show_palm_ref: bool = True,
    is_mock: bool = False,
) -> plt.Figure:
    """Matplotlib static fallback (also used in unit tests & static export)."""
    sub = accuracy_df[accuracy_df["bench"].astype(str).str.lower() == bench.lower()].copy()
    if "params_b" not in sub.columns and "model" in sub.columns:
        sub["params_b"] = _parse_params_b(sub["model"])

    fig, ax = plt.subplots(figsize=(7.6, 3.85), dpi=135)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")

    active_ticks: set[float] = set()
    if not sub.empty:
        std_df = sub[sub["method"].astype(str).str.lower() == "standard"].sort_values("params_b")
        cot_df = sub[sub["method"].astype(str).str.lower() == "cot"].sort_values("params_b")
        std_map = {float(r["params_b"]): float(r["accuracy"]) for _, r in std_df.iterrows()}
        cot_map = {float(r["params_b"]): float(r["accuracy"]) for _, r in cot_df.iterrows()}
        active_ticks.update(std_map.keys())
        active_ticks.update(cot_map.keys())

        if not std_df.empty:
            ax.plot(std_df["params_b"], std_df["accuracy"], color=COLOR_STD, marker="o", linewidth=2.3, markersize=6.5, label="Qwen2.5 Base — Standard", zorder=4)
            for _, row in std_df.iterrows():
                px, py = float(row["params_b"]), float(row["accuracy"])
                suffix = "*" if ("complete" in row and not bool(row["complete"])) else ""
                _put_label(ax, px, py, cot_map.get(px), f"{py:.1f}%{suffix}", COLOR_STD)

        if not cot_df.empty:
            ax.plot(cot_df["params_b"], cot_df["accuracy"], color=COLOR_COT, marker="s", linewidth=2.5, markersize=6.5, label="Qwen2.5 Base — CoT", zorder=5)
            for _, row in cot_df.iterrows():
                px, py = float(row["params_b"]), float(row["accuracy"])
                suffix = "*" if ("complete" in row and not bool(row["complete"])) else ""
                _put_label(ax, px, py, std_map.get(px), f"{py:.1f}%{suffix}", COLOR_COT)

    if show_palm_ref and bench.lower() in PALM_REFERENCE:
        ref = PALM_REFERENCE[bench.lower()]
        active_ticks.update(ref["x"])
        ax.axvspan(22.0, 750.0, color="#F0F9FF", alpha=0.55, zorder=0)
        ax.plot(ref["x"], ref["standard"], color=COLOR_PALM_STD, linestyle="--", marker="^", linewidth=1.5, markersize=5.5, alpha=0.8, label="PaLM gốc — Standard", zorder=2)
        ax.plot(ref["x"], ref["cot"], color=COLOR_PALM_COT, linestyle="--", marker="D", linewidth=1.8, markersize=5.5, alpha=0.9, label="PaLM gốc — CoT", zorder=3)

    if is_mock:
        ax.text(0.5, 0.5, "MOCK DATA\nKHÔNG DÙNG BẢO VỆ", transform=ax.transAxes, fontsize=22, color="#DC2626", alpha=0.2, ha="center", va="center", rotation=16, fontweight="bold")

    ax.set_xscale("log")
    ticks = sorted(active_ticks) or [0.5, 3, 14]
    ax.set_xticks(ticks)
    ax.set_xticklabels([f"{t:g}B" for t in ticks], fontsize=9.5)
    ax.set_ylim(-5, 108)
    ax.set_xlabel("Kích thước mô hình — Số tham số (thang log)", fontsize=10, color="#334155")
    ax.set_ylabel("Accuracy (%)", fontsize=10, color="#334155")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(True, which="major", linestyle=":", color="#E2E8F0", alpha=0.9)
    ax.set_title(f"{'[MOCK] ' if is_mock else ''}Scaling trên {bench.upper()} — Standard vs Chain-of-Thought", fontsize=11.5, fontweight="bold", color="#1E1E2E", pad=8)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.20), ncol=2, frameon=False, fontsize=9)
    fig.subplots_adjust(left=0.09, right=0.97, top=0.90, bottom=0.28)
    return fig
