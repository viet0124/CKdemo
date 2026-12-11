"""Projector-friendly Matplotlib log-scale charts for Tab 1 (Team Overview) & Tab 3 (CSQA)."""

from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

# Reference curves from Wei et al. (2022) Tables 2, 4, 5 (PaLM 8B, 62B, 540B)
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


def _parse_params_b(series: pd.Series) -> pd.Series:
    return series.astype(str).str.upper().str.replace("B", "", regex=False).astype(float)


def plot_scaling_chart(
    accuracy_df: pd.DataFrame,
    bench: str,
    show_palm_ref: bool = True,
    is_mock: bool = False,
) -> plt.Figure:
    """Create a log-scale model scaling chart (Standard vs CoT) with optional faint PaLM reference."""
    sub = accuracy_df[accuracy_df["bench"].astype(str).str.lower() == bench.lower()].copy()
    if "params_b" not in sub.columns and "model" in sub.columns:
        sub["params_b"] = _parse_params_b(sub["model"])

    fig, ax = plt.subplots(figsize=(8.2, 4.4), dpi=130)

    if not sub.empty:
        for method, color, marker, label in [
            ("standard", "#4B5563", "o", "Qwen2.5 Base — Standard"),
            ("cot", "#2563EB", "s", "Qwen2.5 Base — CoT"),
        ]:
            m_df = sub[sub["method"].astype(str).str.lower() == method].sort_values("params_b")
            if not m_df.empty:
                ax.plot(
                    m_df["params_b"],
                    m_df["accuracy"],
                    color=color,
                    marker=marker,
                    linewidth=2.4,
                    markersize=7,
                    label=label,
                )
                for _, row in m_df.iterrows():
                    suffix = "*" if ("complete" in row and not bool(row["complete"])) else ""
                    ax.annotate(
                        f"{row['accuracy']:.1f}%{suffix}",
                        (row["params_b"], row["accuracy"]),
                        textcoords="offset points",
                        xytext=(0, 8 if method == "cot" else -15),
                        ha="center",
                        fontsize=9,
                        color=color,
                        fontweight="bold",
                    )

    if show_palm_ref and bench.lower() in PALM_REFERENCE:
        ref = PALM_REFERENCE[bench.lower()]
        ax.plot(
            ref["x"],
            ref["standard"],
            color="#9CA3AF",
            linestyle="--",
            marker="^",
            linewidth=1.5,
            alpha=0.7,
            label="PaLM ref — Standard (gốc)",
        )
        ax.plot(
            ref["x"],
            ref["cot"],
            color="#60A5FA",
            linestyle="--",
            marker="D",
            linewidth=1.9,
            alpha=0.9,
            label="PaLM ref — CoT (gốc)",
        )
        if bench.lower() == "gsm8k":
            ax.annotate(
                "PaLM 8B: 4.9→4.1%\n(CoT < Std)",
                xy=(8.0, 4.1),
                xytext=(14.0, 14.0),
                fontsize=8,
                color="#1E40AF",
                arrowprops=dict(arrowstyle="->", color="#60A5FA", lw=1.0),
            )

    if is_mock:
        ax.text(
            0.5,
            0.5,
            "MOCK DATA\nKHÔNG DÙNG BẢO VỆ",
            transform=ax.transAxes,
            fontsize=24,
            color="#DC2626",
            alpha=0.22,
            ha="center",
            va="center",
            rotation=18,
            fontweight="bold",
        )

    ax.set_xscale("log")
    ticks = [0.5, 1.5, 3, 7, 14, 62, 540] if show_palm_ref else [0.5, 1.5, 3, 7, 14]
    ax.set_xticks(ticks)
    ax.set_xticklabels([f"{t:g}B" for t in ticks], fontsize=10)
    ax.set_ylim(-2, 106)
    ax.set_xlabel("Kích thước mô hình — Số tham số (thang log)", fontsize=11)
    ax.set_ylabel("Accuracy (%)", fontsize=11)
    title_prefix = "[MOCK DATA] " if is_mock else ""
    ax.set_title(
        f"{title_prefix}Model Scaling trên {bench.upper()}: Standard vs Chain-of-Thought",
        fontsize=12.5,
        fontweight="bold",
        pad=10,
    )
    ax.grid(True, which="major", linestyle=":", alpha=0.5)
    ax.legend(loc="upper left", fontsize=9, frameon=True)

    fig.text(
        0.5,
        0.01,
        "Lưu ý: Qwen2.5 Base (4-bit NF4) khác họ & lượng tử hóa so với PaLM (full precision) — chỉ đối chiếu xu hướng. (*) = chưa đủ mẫu planned.",
        ha="center",
        fontsize=8.5,
        color="#4B5563",
        style="italic",
    )
    fig.tight_layout(rect=[0, 0.04, 1, 1])
    return fig
