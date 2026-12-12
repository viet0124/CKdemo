"""Offline 5-minute defense demo for CK_HTTM (Chain-of-Thought on Qwen2.5 Base).

Clean academic layout:
- Minimal top navigation bar (no bulky header stealing vertical space)
- Numbered section heading (01 / 02 / 03)
- 3 crisp white KPI cards (01 // ..., 02 // ..., 03 // ...)
- Full-width zebra-striped academic tables with right-aligned tabular numbers
- Full-width interactive log-scale scaling chart with hover tooltips

Run:
    demo/run_demo.bat   (Windows)
    demo/run_demo.sh    (Linux/macOS)
"""

from __future__ import annotations

import html
import sys
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from demo.charts import build_interactive_scaling_chart, plot_scaling_chart
from demo.data_loader import DemoBundle, load_demo_bundle

st.set_page_config(
    page_title="CK_HTTM — Chain-of-Thought Demo",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

ACADEMIC_CSS = """
<style>
  .stApp {
    background-color: #F3F5F2;
    color: #1F2937;
  }
  .block-container {
    padding-top: 2.3rem !important;
    padding-bottom: 2.0rem !important;
    padding-left: 2.2rem !important;
    padding-right: 2.2rem !important;
    max-width: 1420px;
  }
  header[data-testid="stHeader"] {
    background: transparent !important;
    height: 2.2rem !important;
  }
  [data-testid="stAppDeployButton"], footer, #MainMenu {
    display: none !important;
  }

  /* Compact top bar: pill status + metadata on one slim line */
  .top-status-bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    margin-bottom: 8px;
    flex-wrap: wrap;
  }
  .sec-heading {
    display: flex;
    align-items: baseline;
    gap: 10px;
    margin: 4px 0 14px 0;
  }
  .sec-num {
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 1.55rem;
    font-weight: 800;
    color: #14532D;
    letter-spacing: -0.02em;
  }
  .sec-title {
    font-size: 1.45rem;
    font-weight: 800;
    color: #111827;
  }
  .meta-pill {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: #FFFFFF;
    border: 1px solid #E2E6E0;
    border-radius: 999px;
    padding: 5px 14px;
    font-size: 0.8rem;
    color: #374151;
    box-shadow: 0 1px 4px rgba(17, 24, 39, 0.04);
  }
  .dot-real { color: #15803D; font-weight: 800; }
  .dot-mock { color: #DC2626; font-weight: 800; }

  /* 3 Crisp White KPI Cards (01 // ..., 02 // ..., 03 // ...) */
  .kpi-light {
    background: #FFFFFF;
    border: 1px solid #E4E8E1;
    border-radius: 14px;
    padding: 16px 20px;
    box-shadow: 0 2px 10px rgba(17, 24, 39, 0.035);
    margin-bottom: 16px;
    min-height: 124px;
  }
  .kpi-tag {
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 0.74rem;
    font-weight: 700;
    color: #166534;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin-bottom: 4px;
  }
  .kpi-desc {
    font-size: 0.85rem;
    color: #4B5563;
    margin-bottom: 6px;
  }
  .kpi-val {
    font-size: 1.65rem;
    font-weight: 800;
    color: #111827;
    line-height: 1.15;
    font-variant-numeric: tabular-nums;
  }
  .kpi-val-warn { color: #B45309; }
  .kpi-foot {
    font-size: 0.78rem;
    color: #6B7280;
    margin-top: 6px;
  }

  /* Sub-section caption above tables & charts */
  .sub-caption {
    font-size: 0.94rem;
    font-weight: 700;
    color: #1F2937;
    margin: 14px 0 8px 0;
  }

  /* Full-width Zebra-Striped Academic Table */
  .acad-table-wrap {
    background: #FFFFFF;
    border: 1px solid #E2E6E0;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 2px 8px rgba(17, 24, 39, 0.03);
    margin-bottom: 14px;
  }
  .acad-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 13.8px;
    color: #1F2937;
  }
  .acad-table thead th {
    background: #DDE2DA;
    color: #29322A;
    font-weight: 700;
    font-size: 13px;
    padding: 10px 14px;
    text-align: left;
    border-bottom: 1px solid #CFD6CC;
  }
  .acad-table thead th.num, .acad-table tbody td.num {
    text-align: right;
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-variant-numeric: tabular-nums;
  }
  .acad-table tbody td {
    padding: 10px 14px;
    border-bottom: 1px solid #EEF1EC;
    vertical-align: middle;
  }
  .acad-table tbody tr:nth-child(even) td {
    background: #F7F8F6;
  }
  .acad-table tbody tr:hover td {
    background: #EDF3EE;
  }
  .val-best {
    font-weight: 800;
    color: #14532D;
    background: #DCFCE7;
    padding: 2px 8px;
    border-radius: 6px;
  }
  .st-ok {
    display: inline-block;
    padding: 2px 9px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 700;
    background: #DCFCE7;
    color: #166534;
  }
  .st-pend {
    display: inline-block;
    padding: 2px 9px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 700;
    background: #FEF3C7;
    color: #92400E;
  }

  /* White chart container */
  .chart-card {
    background: #FFFFFF;
    border: 1px solid #E2E6E0;
    border-radius: 12px;
    padding: 14px 16px 8px 16px;
    box-shadow: 0 2px 8px rgba(17, 24, 39, 0.03);
    margin-bottom: 14px;
  }

  /* Side-by-side comparison cards (Tab 2 & Tab 3) */
  .cmp-card {
    background: #FFFFFF;
    border: 1px solid #E2E6E0;
    border-radius: 12px;
    padding: 14px 16px;
    box-shadow: 0 2px 8px rgba(17, 24, 39, 0.03);
    margin-bottom: 12px;
  }
  .accent-pass { border-left: 5px solid #15803D; }
  .accent-fail { border-left: 5px solid #DC2626; }
  .accent-neutral { border-left: 5px solid #14532D; }
  .cmp-title { font-size: 0.98rem; font-weight: 700; margin-bottom: 8px; color: #111827; }
  .raw-box {
    background: #F8FAF8;
    border: 1px solid #E2E6E0;
    border-radius: 8px;
    padding: 10px 12px;
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 0.86rem;
    white-space: pre-wrap;
    color: #1F2937;
    max-height: 230px;
    overflow-y: auto;
  }
  .badge-inline {
    display: inline-block;
    padding: 2px 9px;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 700;
    margin-left: 6px;
  }
  .b-ok   { background: #DCFCE7; color: #166534; }
  .b-err  { background: #FEE2E2; color: #991B1B; }
  .b-warn { background: #FEF3C7; color: #92400E; }

  /* Pill-style navigation tabs (inspired by bottom pill switcher in reference) */
  .stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background: #FFFFFF;
    border: 1px solid #E2E6E0;
    border-radius: 999px;
    padding: 5px 8px;
    width: fit-content;
    margin-bottom: 14px;
    box-shadow: 0 2px 8px rgba(17, 24, 39, 0.04);
  }
  .stTabs [data-baseweb="tab"] {
    border-radius: 999px;
    padding: 7px 18px;
    font-weight: 600;
    font-size: 0.9rem;
    color: #374151;
    background: transparent !important;
  }
  .stTabs [aria-selected="true"] {
    background-color: #14532D !important;
    color: #FFFFFF !important;
  }
  .stTabs [data-baseweb="tab-highlight"] {
    display: none !important;
  }

  /* Group label for bottom accordions */
  .group-lbl {
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 0.78rem;
    font-weight: 700;
    color: #14532D;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin: 10px 0 6px 0;
  }
  .sb-tbl { width: 100%; font-size: 12px; border-collapse: collapse; }
  .sb-tbl td { padding: 4px 2px; border-bottom: 1px solid #EEF1EC; }
</style>
"""
st.markdown(ACADEMIC_CSS, unsafe_allow_html=True)


@st.cache_resource(show_spinner="Đang tải mô hình Qwen2.5 Base (chỉ tải 1 lần)...")
def _cached_qwen_model(size: str):
    from demo.live_runner import load_qwen_base_model
    return load_qwen_base_model(size)


def _resolve_rel(rel_path: str) -> Path:
    p = Path(rel_path)
    return p if p.is_absolute() else (REPO_ROOT / p)


def _format_duration(total_seconds: float) -> str:
    secs = int(round(total_seconds))
    hrs, rem = divmod(secs, 3600)
    mins, s = divmod(rem, 60)
    return f"{hrs}h {mins:02d}m" if hrs > 0 else f"{mins}m {s:02d}s"


def _render_mock_banner(bundle: DemoBundle) -> None:
    if bundle.is_mock:
        st.error(
            "🚨 **CẢNH BÁO: ĐANG DÙNG DỮ LIỆU MẪU (MOCK)** — "
            "Chưa tìm thấy dữ liệu thật tại `team_report/report/`. **TUYỆT ĐỐI KHÔNG** dùng số liệu này để báo cáo hay bảo vệ!",
            icon="🚨",
        )


def _section_heading(num: str, title: str) -> None:
    st.markdown(
        f'<div class="sec-heading"><span class="sec-num">{html.escape(num)}</span>'
        f'<span class="sec-title">{html.escape(title)}</span></div>',
        unsafe_allow_html=True,
    )


def _kpi_light_html(tag: str, desc: str, value: str, foot: str, warn: bool = False) -> str:
    v_cls = "kpi-val kpi-val-warn" if warn else "kpi-val"
    return (
        f'<div class="kpi-light">'
        f'<div class="kpi-tag">{html.escape(tag)}</div>'
        f'<div class="kpi-desc">{html.escape(desc)}</div>'
        f'<div class="{v_cls}">{html.escape(value)}</div>'
        f'<div class="kpi-foot">{html.escape(foot)}</div>'
        f"</div>"
    )


def _render_scaling_chart(df: pd.DataFrame, bench: str, show_palm: bool, is_mock: bool) -> None:
    try:
        chart = build_interactive_scaling_chart(df, bench, show_palm_ref=show_palm, is_mock=is_mock)
        if chart is not None:
            st.altair_chart(chart, use_container_width=True)
            return
    except Exception:
        pass
    fig = plot_scaling_chart(df, bench, show_palm_ref=show_palm, is_mock=is_mock)
    st.pyplot(fig, clear_figure=True)


def _render_accuracy_table(df: pd.DataFrame) -> None:
    """Full-width academic zebra-striped table with right-aligned tabular numbers."""
    max_acc = float(df["accuracy"].max()) if "accuracy" in df.columns and not df.empty else None
    rows_html = []
    for _, row in df.iterrows():
        model = html.escape(f"Qwen2.5-{row.get('model', '')} Base")
        bench = html.escape(str(row.get("bench", "")))
        method = html.escape(str(row.get("method", "")))
        n_val = int(row["n"]) if "n" in row and pd.notna(row["n"]) else 0
        plan = int(row["planned"]) if "planned" in row and pd.notna(row["planned"]) else n_val
        acc = float(row["accuracy"]) if "accuracy" in row and pd.notna(row["accuracy"]) else 0.0
        lo = row.get("lo", row.get("ci_low", None))
        hi = row.get("hi", row.get("ci_high", None))
        ci_txt = f"[{float(lo):.1f}, {float(hi):.1f}]" if (pd.notna(lo) and pd.notna(hi)) else "—"
        tok = row.get("tokens_mean", None)
        tok_txt = f"{float(tok):.1f}" if pd.notna(tok) else "—"
        is_complete = bool(row.get("complete", n_val >= plan))
        acc_cell = (
            f'<span class="val-best">{acc:.1f}%</span>'
            if (max_acc is not None and abs(acc - max_acc) < 1e-6)
            else f"{acc:.1f}%"
        )
        status_cell = '<span class="st-ok">Completed</span>' if is_complete else '<span class="st-pend">Pending</span>'
        rows_html.append(
            f"<tr><td><strong>{model}</strong></td><td>{bench}</td><td>{method}</td>"
            f'<td class="num">{n_val}/{plan}</td><td class="num">{acc_cell}</td>'
            f'<td class="num">{ci_txt}</td><td class="num">{tok_txt}</td><td class="num">{status_cell}</td></tr>'
        )
    st.markdown(
        '<div class="sub-caption">Bảng tổng hợp chỉ số các cấu hình thực nghiệm (<code>accuracy_completion.csv</code>)</div>'
        '<div class="acad-table-wrap"><table class="acad-table"><thead><tr>'
        "<th>Mô hình</th><th>Benchmark</th><th>Phương pháp</th>"
        '<th class="num">Tiến độ (n/plan)</th><th class="num">Accuracy (↑)</th>'
        '<th class="num">95% CI (%)</th><th class="num">Mean Tokens</th><th class="num">Trạng thái</th>'
        "</tr></thead><tbody>" + "".join(rows_html) + "</tbody></table></div>",
        unsafe_allow_html=True,
    )


def _render_paired_table(df: pd.DataFrame) -> None:
    """Academic zebra-striped table for paired_comparison.csv."""
    rows_html = []
    for _, row in df.iterrows():
        model = html.escape(f"Qwen2.5-{row.get('model', '')}")
        bench = html.escape(str(row.get("bench", "")))
        n_p = int(row.get("pairs", row.get("n_paired", 0)))
        std_v = float(row.get("standard_pct", row.get("std_acc", 0.0)))
        cot_v = float(row.get("cot_pct", row.get("cot_acc", 0.0)))
        gain = float(row.get("gain_pp", row.get("delta_pp", 0.0)))
        lo = row.get("lo", row.get("ci_low", None))
        hi = row.get("hi", row.get("ci_high", None))
        ci_txt = f"[{float(lo):+.1f}, {float(hi):+.1f}]" if (pd.notna(lo) and pd.notna(hi)) else "—"
        pval = row.get("mcnemar_p", None)
        p_txt = f"{float(pval):.4f}" if pd.notna(pval) else "—"
        rows_html.append(
            f"<tr><td><strong>{model}</strong></td><td>{bench}</td>"
            f'<td class="num">{n_p}</td><td class="num">{std_v:.1f}%</td><td class="num">{cot_v:.1f}%</td>'
            f'<td class="num"><strong>{gain:+.1f} pp</strong></td><td class="num">{ci_txt}</td><td class="num">{p_txt}</td></tr>'
        )
    st.markdown(
        '<div class="acad-table-wrap"><table class="acad-table"><thead><tr>'
        "<th>Mô hình</th><th>Benchmark</th>"
        '<th class="num">Pairs (n)</th><th class="num">Standard (%)</th><th class="num">CoT (%)</th>'
        '<th class="num">Δ CoT (pp)</th><th class="num">95% Paired CI</th><th class="num">McNemar p</th>'
        "</tr></thead><tbody>" + "".join(rows_html) + "</tbody></table></div>",
        unsafe_allow_html=True,
    )


def _lookup_group_stats(bundle: DemoBundle, bench: str, model: str) -> str:
    df = bundle.accuracy_df
    if df is None or df.empty:
        return "Xu hướng chung xem Tab 1."
    sub = df[
        (df["bench"].astype(str).str.lower() == bench.lower())
        & (df["model"].astype(str).str.upper() == model.upper())
    ]
    std_rows = sub[sub["method"].astype(str).str.lower() == "standard"]
    cot_rows = sub[sub["method"].astype(str).str.lower() == "cot"]
    if std_rows.empty or cot_rows.empty:
        return f"Xu hướng chung cho {bench.upper()} ({model}) xem Tab 1."
    s_acc = float(std_rows.iloc[0]["accuracy"])
    c_acc = float(cot_rows.iloc[0]["accuracy"])
    n_val = int(cot_rows.iloc[0]["n"])
    planned = int(cot_rows.iloc[0].get("planned", n_val))
    return (
        f"Ca minh họa chọn tay; xu hướng chung xem Tab 1: "
        f"{bench.upper()} ({model}) — Standard {s_acc:.1f}% → CoT {c_acc:.1f}% (n = {n_val}/{planned})."
    )


def _render_side_by_side(sample: dict[str, Any], bundle: DemoBundle, manual_n: int, story: str = "") -> None:
    st.caption(f"ℹ️ {_lookup_group_stats(bundle, sample['bench'], sample['model'])}")
    if story:
        st.info(f"**Điểm nhấn:** {story}")

    q_html = html.escape(str(sample.get("question", "")))
    gold_html = html.escape(str(sample.get("gold", "")))
    meta_html = html.escape(f"{sample['bench'].upper()} // {sample['model']} // ID: {sample['sample_id']}")
    st.markdown(
        f'<div class="cmp-card accent-neutral">'
        f'<div class="kpi-tag">{meta_html}</div>'
        f'<div style="font-size:0.97rem;color:#111827;margin:4px 0 8px 0;">{q_html}</div>'
        f'<div><strong>Nhãn đúng (Gold):</strong> <span class="badge-inline b-ok">{gold_html}</span></div>'
        f"</div>",
        unsafe_allow_html=True,
    )

    col_std, col_cot = st.columns(2, gap="medium")
    for col, title, raw_key, pred_key, ok_key, trunc_key in [
        (col_std, "Standard Prompting", "std_raw", "std_pred", "std_correct", "std_truncated"),
        (col_cot, "Chain-of-Thought Prompting", "cot_raw", "cot_pred", "cot_correct", "cot_truncated"),
    ]:
        with col:
            ok = bool(sample.get(ok_key))
            accent = "accent-pass" if ok else "accent-fail"
            badge = '<span class="badge-inline b-ok">✓ ĐÚNG</span>' if ok else '<span class="badge-inline b-err">✕ SAI</span>'
            trunc = '<span class="badge-inline b-warn">⚠ Truncated</span>' if sample.get(trunc_key) else ""
            raw_txt = html.escape(str(sample.get(raw_key) or "(trống)"))
            pred_txt = html.escape(str(sample.get(pred_key)))
            st.markdown(
                f'<div class="cmp-card {accent}">'
                f'<div class="cmp-title">{title} {badge}{trunc}</div>'
                f'<div class="raw-box">{raw_txt}</div>'
                f'<div style="margin-top:8px;font-size:0.88rem;"><strong>Trích xuất <code>extract()</code>:</strong> <code>{pred_txt}</code></div>'
                f"</div>",
                unsafe_allow_html=True,
            )

    err = sample.get("error_type") or ""
    if err:
        st.warning(
            f"**Phân loại lỗi (`error_type`):** `{err}` — *Nhóm gán thủ công theo Appendix D.2 (n = {manual_n} mẫu được đọc tay).*"
        )


def _filter_samples(samples: list[dict[str, Any]], bench: str, model: str, status_filter: str) -> list[dict[str, Any]]:
    out = [
        s for s in samples
        if (bench == "Tất cả" or s["bench"].lower() == bench.lower())
        and (model == "Tất cả" or s["model"].upper() == model.upper())
    ]
    if status_filter == "CoT đúng / Std sai":
        return [s for s in out if s.get("cot_correct") and not s.get("std_correct")]
    if status_filter == "Std đúng / CoT sai":
        return [s for s in out if s.get("std_correct") and not s.get("cot_correct")]
    if status_filter == "Lỗi format / Truncated":
        return [
            s for s in out
            if s.get("std_truncated")
            or s.get("cot_truncated")
            or s.get("std_pred") is None
            or s.get("cot_pred") is None
            or "invalid" in str(s.get("cot_status", "")).lower()
            or "invalid" in str(s.get("std_status", "")).lower()
            or "format" in str(s.get("cot_status", "")).lower()
            or "format" in str(s.get("std_status", "")).lower()
        ]
    return out


def _render_tab1(bundle: DemoBundle) -> None:
    _render_mock_banner(bundle)
    _section_heading("01", "Tổng hợp Chỉ số Thực nghiệm & Biểu đồ Scaling")

    if bundle.accuracy_df is None or bundle.accuracy_df.empty:
        st.warning("Thiếu file `accuracy_completion.csv` — không thể vẽ biểu đồ scaling và bảng tổng hợp.")
        return

    df = bundle.accuracy_df.copy()
    benches = sorted(df["bench"].astype(str).unique().tolist())
    default_idx = benches.index("gsm8k") if "gsm8k" in benches else 0

    total_done = int(df["n"].sum()) if "n" in df.columns else 0
    total_plan = int(df["planned"].sum()) if "planned" in df.columns else total_done
    pct_done = (100.0 * total_done / total_plan) if total_plan else 0.0
    n_models = df["model"].nunique() if "model" in df.columns else 0
    best_row = df.loc[df["accuracy"].idxmax()] if "accuracy" in df.columns else None
    best_val = f"{best_row['accuracy']:.1f}%" if best_row is not None else "—"
    best_foot = f"{best_row['bench'].upper()} · Qwen2.5-{best_row['model']} ({best_row['method']})" if best_row is not None else ""

    incomplete_cnt = int((df["n"] < df["planned"]).sum()) if {"n", "planned"}.issubset(df.columns) else 0
    missing_cnt = len(bundle.missing_files) + len(bundle.empty_files)
    exp_val = "Completed" if incomplete_cnt == 0 else f"Partial ({incomplete_cnt} ô thiếu)"
    integrity_foot = (
        "Data Integrity: Full (đủ toàn bộ bảng & log)"
        if missing_cnt == 0
        else f"Data Integrity: Partial ({missing_cnt} file phụ thiếu/rỗng)"
    )

    # 3 Crisp White Light-Cards (01 // ..., 02 // ..., 03 // ...)
    k1, k2, k3 = st.columns(3, gap="medium")
    with k1:
        st.markdown(
            _kpi_light_html(
                "01 // TIẾN ĐỘ THỰC NGHIỆM",
                "Tổng số lượt suy luận (Qwen2.5 Base · 4-bit NF4)",
                f"{total_done:,} / {total_plan:,}",
                f"{pct_done:.1f}% hoàn tất · {len(benches)} benchmark · {n_models} kích cỡ mô hình",
            ),
            unsafe_allow_html=True,
        )
    with k2:
        st.markdown(
            _kpi_light_html(
                "02 // ĐỘ CHÍNH XÁC CAO NHẤT",
                "Kết quả tốt nhất trong ma trận đã chạy",
                best_val,
                best_foot,
            ),
            unsafe_allow_html=True,
        )
    with k3:
        st.markdown(
            _kpi_light_html(
                "03 // TRẠNG THÁI & TOÀN VẸN",
                "Tách biệt tiến độ chạy và độ đủ file báo cáo",
                exp_val,
                integrity_foot,
                warn=(incomplete_cnt > 0),
            ),
            unsafe_allow_html=True,
        )

    # Full-width Academic Table (clean, zero squishing, immediately scannable)
    _render_accuracy_table(df)

    # Full-width Interactive Scaling Chart right below
    c_lbl, c_sel, c_chk = st.columns([1.8, 1.0, 1.3])
    with c_lbl:
        st.markdown('<div class="sub-caption" style="margin-top:6px;">Biểu đồ Scaling theo quy mô mô hình (Standard vs CoT)</div>', unsafe_allow_html=True)
    with c_sel:
        selected_bench = st.selectbox("Chọn Benchmark:", benches, index=default_idx, label_visibility="collapsed")
    with c_chk:
        show_palm = st.checkbox("Hiện đường tham chiếu PaLM (8B/62B/540B)", value=True)
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    _render_scaling_chart(df, selected_bench, show_palm=show_palm, is_mock=bundle.is_mock)
    st.markdown("</div>", unsafe_allow_html=True)

    # Grouped Secondary Tables for Q&A
    g1, g2 = st.columns(2, gap="medium")
    with g1:
        st.markdown('<div class="group-lbl">01 // Statistical Analysis</div>', unsafe_allow_html=True)
        with st.expander("So sánh ghép cặp (`paired_comparison.csv` — Paired CI & McNemar)"):
            if bundle.paired_df is not None and not bundle.paired_df.empty:
                _render_paired_table(bundle.paired_df)
            else:
                st.info("Chưa có dữ liệu `paired_comparison.csv`.")
        with st.expander("Đối chiếu trực tiếp Bài báo Gốc (`paper_comparison.csv`)"):
            if bundle.paper_df is not None and not bundle.paper_df.empty:
                st.dataframe(bundle.paper_df, use_container_width=True, hide_index=True)
            else:
                st.info("Chưa có file `paper_comparison.csv`.")
    with g2:
        st.markdown('<div class="group-lbl">02 // Error & Domain Analysis</div>', unsafe_allow_html=True)
        with st.expander("Sụt giảm Symbolic In-domain → OOD (`symbolic_ood_drop.csv`)"):
            if bundle.ood_df is not None and not bundle.ood_df.empty:
                st.dataframe(bundle.ood_df, use_container_width=True, hide_index=True)
            else:
                st.info("Chưa có dữ liệu Symbolic trong `symbolic_ood_drop.csv`.")
        with st.expander("Hậu xử lý External Calculator trên GSM8K (`calculator/accuracy.csv`)"):
            if bundle.calculator_df is not None and not bundle.calculator_df.empty:
                st.dataframe(bundle.calculator_df, use_container_width=True, hide_index=True)
            else:
                st.info("Chưa có dữ liệu `calculator/accuracy.csv` (chạy khi có GSM8K).")


def _render_tab4_live() -> None:
    _section_heading("04", "Thử nghiệm Trực tiếp — Qwen2.5 Base (Live Q&A)")
    st.markdown(
        '<div class="cmp-card accent-neutral">'
        '<div class="kpi-tag">CHẾ ĐỘ Q&A TÙY CHỌN · KHÔNG CHẠY TRONG 2P30S DEMO CHÍNH</div>'
        '<div style="font-size:0.9rem;color:#374151;margin-top:4px;">'
        'Sử dụng đúng trọng số & revision <code>Qwen2.5 Base</code> trong <code>configs/base.yaml</code>, '
        'đúng <code>Prompt(...).render()</code>, điều kiện dừng <code>NEXT_QUESTION</code> và bộ trích xuất '
        '<code>src.core.evaluator.evaluate()</code>. Không nạp model cho tới khi bấm chạy. '
        'Khuyến nghị <strong>0.5B</strong> (hoặc 1.5B) trên CPU, <strong>3B</strong> trên GPU.'
        "</div></div>",
        unsafe_allow_html=True,
    )

    c1, c2, c3 = st.columns([1.2, 1.0, 0.8])
    with c1:
        live_bench = st.selectbox("Chọn tác vụ (Benchmark):", ["gsm8k", "commonsenseqa", "coin_flip", "last_letter"], key="live_bench")
    with c2:
        live_size = st.selectbox("Kích thước Qwen2.5 Base:", ["0.5B", "1.5B", "3B", "7B"], index=0, key="live_size")
    with c3:
        timeout_sec = st.number_input("Timeout (giây/lượt):", min_value=5, max_value=60, value=25, step=5, key="live_timeout")

    default_questions = {
        "gsm8k": "Roger has 5 tennis balls. He buys 2 more cans of tennis balls. Each can has 3 tennis balls. How many tennis balls does he have now?",
        "commonsenseqa": "Where would you find a large dining room containing a fancy chandelier? Answer Choices: (a) mansion (b) every house (c) own home (d) table (e) restaurant",
        "coin_flip": "A coin is heads up. Phoebe flips the coin. Osvaldo does not flip the coin. Is the coin still heads up?",
        "last_letter": 'Take the last letters of the words in "Lady Gaga" and concatenate them.',
    }
    live_q = st.text_area(
        "Nhập câu hỏi giảng viên yêu cầu kiểm tra:",
        value=default_questions[live_bench],
        height=95,
        key=f"live_q_{live_bench}",
    )

    if st.button("▶ Chạy Standard vs Chain-of-Thought (Qwen2.5 Base)", type="primary", key="btn_live_run"):
        try:
            from demo.live_runner import run_live_comparison
            model, tok, device_label = _cached_qwen_model(live_size)
            st.caption(f"Thiết bị đang chạy: `{device_label}` · Model: `Qwen/Qwen2.5-{live_size}`")
            with st.spinner("Đang sinh lời giải Standard và Chain-of-Thought..."):
                res = run_live_comparison(model, tok, live_bench, live_q, timeout_sec=float(timeout_sec))

            col_l, col_r = st.columns(2, gap="medium")
            for col, title, key_m in [
                (col_l, "Standard Prompting", "standard"),
                (col_r, "Chain-of-Thought Prompting", "cot"),
            ]:
                with col:
                    item = res[key_m]
                    raw_txt = html.escape(str(item["raw"] or "(trống)"))
                    pred_txt = html.escape(str(item["pred"]))
                    sec_txt = html.escape(f"{item['seconds']}s")
                    st.markdown(
                        f'<div class="cmp-card accent-neutral">'
                        f'<div class="cmp-title">{title} <span class="badge-inline" style="background:#E5E7EB;color:#374151;">{sec_txt}</span></div>'
                        f'<div class="raw-box">{raw_txt}</div>'
                        f'<div style="margin-top:8px;font-size:0.9rem;"><strong>Trích xuất <code>extract()</code>:</strong> '
                        f'<span class="badge-inline b-ok">{pred_txt}</span></div>'
                        f"</div>",
                        unsafe_allow_html=True,
                    )
        except Exception as exc:
            st.error(f"Không thể chạy Live trên máy này: {exc}")
            st.info(
                "Nếu máy thi chưa cài `torch`/`transformers` hoặc không có mạng tải weight, "
                "hãy chuyển lại **Tab 02 (Lọc tự do)** để mở bất kỳ câu hỏi nào trong toàn bộ tập log thật đã chạy."
            )


def _render_tab2(bundle: DemoBundle) -> None:
    _render_mock_banner(bundle)
    _section_heading("02", "So sánh trực tiếp Standard vs Chain-of-Thought từ Log")

    if not bundle.samples:
        st.warning("Thiếu file `samples.jsonl` / `predictions.jsonl` — không có mẫu log để hiển thị.")
    else:
        manual_n = int(bundle.pinned.get("manual_error_annotation_n", 0))
        pinned_list = bundle.pinned.get("tab2_pinned", [])
        default_mode_idx = 0 if pinned_list else 1
        mode = st.radio(
            "Chế độ xem:",
            ["Ca ghim sẵn (1-click cho Demo)", "Lọc tự do từ toàn bộ Log (cho Q&A)"],
            index=default_mode_idx,
            horizontal=True,
        )

        if mode.startswith("Ca ghim"):
            if not pinned_list:
                st.info("Chưa có `tab2_pinned` trong `pinned.json`. Hãy chuyển sang **Lọc tự do**.")
            else:
                chosen_label = st.selectbox("Chọn ca ghim sẵn:", [p["label"] for p in pinned_list])
                chosen = next(p for p in pinned_list if p["label"] == chosen_label)
                match = next(
                    (
                        s for s in bundle.samples
                        if s["sample_id"] == chosen["sample_id"]
                        and s["bench"].lower() == chosen["bench"].lower()
                        and s["model"].upper() == chosen["model"].upper()
                    ),
                    None,
                )
                if match is None:
                    st.warning(f"Không tìm thấy mẫu `{chosen['sample_id']}` ({chosen['model']}).")
                else:
                    _render_side_by_side(match, bundle, manual_n, story=chosen.get("story", ""))
        else:
            benches = ["Tất cả"] + sorted({s["bench"] for s in bundle.samples})
            models = ["Tất cả"] + sorted({s["model"] for s in bundle.samples})
            c1, c2, c3, c4 = st.columns([1.1, 0.9, 1.3, 0.8])
            with c1:
                b_sel = st.selectbox("Benchmark:", benches, key="t2_bench")
            with c2:
                m_sel = st.selectbox("Model:", models, key="t2_model")
            with c3:
                st_sel = st.selectbox(
                    "Trạng thái:",
                    ["CoT đúng / Std sai", "Std đúng / CoT sai", "Lỗi format / Truncated", "Tất cả"],
                    key="t2_status",
                )
            filtered = _filter_samples(bundle.samples, b_sel, m_sel, st_sel)
            with c4:
                idx = st.number_input("Ca số:", min_value=1, max_value=max(1, len(filtered)), value=1, step=1)
            if not filtered:
                st.info(f"Hiện **0 / 0** ca thỏa bộ lọc `{st_sel}`.")
            else:
                st.markdown(
                    f"**Hiện {int(idx)} / {len(filtered)} ca `{st_sel}`** "
                    f"*(Nhãn `error_type`: nhóm gán thủ công, n = {manual_n} mẫu)*"
                )
                _render_side_by_side(filtered[int(idx) - 1], bundle, manual_n)


def _render_csqa_kpi_strip(bundle: DemoBundle) -> None:
    pdf = bundle.paired_df
    if pdf is None or pdf.empty or "bench" not in pdf.columns:
        return
    csqa_p = pdf[pdf["bench"].astype(str).str.lower() == "commonsenseqa"].copy()
    if csqa_p.empty:
        return

    cols = st.columns(min(3, len(csqa_p)), gap="medium")
    all_nonsig = True
    for i, (_, row) in enumerate(csqa_p.head(3).iterrows()):
        std_v = float(row.get("standard_pct", row.get("std_acc", 0.0)))
        cot_v = float(row.get("cot_pct", row.get("cot_acc", 0.0)))
        gain = float(row.get("gain_pp", row.get("delta_pp", 0.0)))
        pval = row.get("mcnemar_p", None)
        lo = row.get("lo", row.get("ci_low", None))
        hi = row.get("hi", row.get("ci_high", None))
        if pd.notna(pval) and float(pval) < 0.05:
            all_nonsig = False
        p_txt = f"McNemar p = {float(pval):.3f}" if pd.notna(pval) else ""
        ci_txt = f"95% CI [{float(lo):+.1f}, {float(hi):+.1f}]" if (pd.notna(lo) and pd.notna(hi)) else ""
        with cols[i]:
            st.markdown(
                _kpi_light_html(
                    f"0{i + 1} // QWEN2.5-{row['model']} BASE",
                    f"Standard {std_v:.1f}% → CoT {cot_v:.1f}%",
                    f"{gain:+.1f} pp",
                    f"{ci_txt} · {p_txt}",
                ),
                unsafe_allow_html=True,
            )

    if all_nonsig:
        st.info(
            "**Diễn giải thống kê (n = 200):** Mọi mức chênh lệch đều **không có ý nghĩa thống kê** (McNemar p ≥ 0.05) — "
            "nên kết luận **không phát hiện lợi ích của CoT trên CSQA** (không khẳng định CoT gây hại). "
            "Điều này **khớp tinh thần bài gốc**: PaLM 540B chỉ tăng nhẹ (78.1→79.9%) còn GPT-3 175B cũng thấp hơn Standard (79.5→73.5%, Table 4)."
        )


def _render_tab3(bundle: DemoBundle) -> None:
    _render_mock_banner(bundle)
    _section_heading("03", "Góc nhìn TV2 — CommonsenseQA (Đối chiếu A–E & Bất đồng 2 chiều)")
    _render_csqa_kpi_strip(bundle)

    if bundle.accuracy_df is not None and not bundle.accuracy_df.empty:
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        _render_scaling_chart(bundle.accuracy_df, "commonsenseqa", show_palm=True, is_mock=bundle.is_mock)
        st.markdown("</div>", unsafe_allow_html=True)

    csqa_samples = [s for s in bundle.samples if s["bench"].lower() == "commonsenseqa"]
    if not csqa_samples:
        st.warning("Chưa có mẫu `commonsenseqa` trong `samples.jsonl`.")
        return

    manual_n = int(bundle.pinned.get("manual_error_annotation_n", 0))
    pinned_csqa = bundle.pinned.get("tab3_pinned", [])
    chosen_sample: dict[str, Any] | None = None
    story = ""

    st.markdown('<div class="sub-caption">Cặp bất đồng 2 chiều & Bảng đối chiếu lựa chọn A–E</div>', unsafe_allow_html=True)
    if pinned_csqa:
        lbl = st.selectbox("Chọn ca CSQA ghim sẵn:", [p["label"] for p in pinned_csqa])
        p_item = next(p for p in pinned_csqa if p["label"] == lbl)
        story = p_item.get("story", "")
        chosen_sample = next(
            (s for s in csqa_samples if s["sample_id"] == p_item["sample_id"] and s["model"].upper() == p_item["model"].upper()),
            csqa_samples[0],
        )
    else:
        c_dir, c_mod, c_num = st.columns([1.4, 0.9, 0.7])
        with c_dir:
            direction = st.selectbox(
                "Hướng bất đồng:",
                ["CoT đúng / Std sai", "Std đúng / CoT sai", "Tất cả bất đồng (Std ≠ CoT)"],
                key="t3_dir",
            )
        with c_mod:
            csqa_models = ["Tất cả"] + sorted({s["model"] for s in csqa_samples})
            m3 = st.selectbox("Model:", csqa_models, index=len(csqa_models) - 1, key="t3_mod")
        pool = [s for s in csqa_samples if m3 == "Tất cả" or s["model"] == m3]
        if direction == "CoT đúng / Std sai":
            pool = [s for s in pool if s.get("cot_correct") and not s.get("std_correct")]
        elif direction == "Std đúng / CoT sai":
            pool = [s for s in pool if s.get("std_correct") and not s.get("cot_correct")]
        else:
            pool = [s for s in pool if s.get("std_correct") != s.get("cot_correct")]
        with c_num:
            idx = st.number_input("Ca:", min_value=1, max_value=max(1, len(pool)), value=1, step=1, key="t3_idx")
        if pool:
            st.caption(f"Hiện **{int(idx)} / {len(pool)}** ca `{direction}`")
            chosen_sample = pool[int(idx) - 1]
        else:
            st.info(f"Không có ca nào thỏa `{direction}` cho model `{m3}`.")

    if chosen_sample is not None:
        options = chosen_sample.get("options") or {}
        if options:
            gold = str(chosen_sample.get("gold", "")).upper()
            std_p = str(chosen_sample.get("std_pred") or "").upper()
            cot_p = str(chosen_sample.get("cot_pred") or "").upper()
            opt_rows = []
            for k in ["A", "B", "C", "D", "E"]:
                if k in options:
                    tags = []
                    if k == gold:
                        tags.append('<span class="badge-inline b-ok">★ GOLD</span>')
                    if k == std_p:
                        tags.append('<span class="badge-inline" style="background:#E5E7EB;color:#374151;">Standard</span>')
                    if k == cot_p:
                        tags.append('<span class="badge-inline" style="background:#DCFCE7;color:#14532D;">CoT</span>')
                    opt_rows.append(
                        f"<tr><td><strong>({k.lower()})</strong></td>"
                        f"<td>{html.escape(str(options[k]))}</td>"
                        f'<td class="num">{" ".join(tags)}</td></tr>'
                    )
            st.markdown(
                '<div class="acad-table-wrap"><table class="acad-table"><thead><tr>'
                '<th>Nhãn</th><th>Nội dung lựa chọn (Option Text)</th><th class="num">Đánh dấu</th>'
                f"</tr></thead><tbody>{''.join(opt_rows)}</tbody></table></div>",
                unsafe_allow_html=True,
            )
        _render_side_by_side(chosen_sample, bundle, manual_n, story=story)


def _render_sidebar_file_status(report_dir: Path, demo_dir: Path) -> None:
    targets = [
        ("accuracy_completion.csv", report_dir / "accuracy_completion.csv"),
        ("paired_comparison.csv", report_dir / "paired_comparison.csv"),
        ("paper_comparison.csv", report_dir / "paper_comparison.csv"),
        ("symbolic_ood_drop.csv", report_dir / "symbolic_ood_drop.csv"),
        ("calculator/accuracy.csv", report_dir / "calculator" / "accuracy.csv"),
        ("pinned.json", demo_dir / "pinned.json"),
    ]
    rows_html = []
    total_bytes = 0
    for label, path in targets:
        if not path.is_file():
            badge = '<span style="color:#B45309;">⚠️ Thiếu</span>'
        elif path.stat().st_size == 0:
            badge = '<span style="color:#0369A1;">ℹ️ 0 B (rỗng)</span>'
        else:
            sz = path.stat().st_size
            total_bytes += sz
            badge = f'<span style="color:#15803D;">✓ {sz/1024:.1f} KB</span>'
        rows_html.append(f"<tr><td><code>{html.escape(label)}</code></td><td style='text-align:right;'>{badge}</td></tr>")
    st.markdown(
        f'<table class="sb-tbl">{"".join(rows_html)}'
        f"<tr><td><strong>Tổng dung lượng</strong></td><td style='text-align:right;'><strong>{total_bytes/1024:.1f} KB</strong></td></tr>"
        "</table>",
        unsafe_allow_html=True,
    )


def main() -> None:
    with st.sidebar:
        st.markdown("### 🧪 CẤU HÌNH NGUỒN DỮ LIỆU")
        preset_src = st.radio(
            "Nguồn dữ liệu:",
            ["team_report/report (Chính thức)", "local/result/report (Local dev)"],
            index=0,
        )
        default_rel = "local/result/report" if preset_src.startswith("local/") else "team_report/report"
        report_rel = st.text_input("Report CSV (tương đối):", value=default_rel)
        demo_rel = st.text_input("Samples/Pinned (tương đối):", value="demo/data")
        st.markdown("---")
        st.markdown("**Chế độ:** `100% Offline Replay`")
        st.caption("Kịch bản 2p30s: **01 → 02 → 03** (1 người cầm chuột).")

    report_path = _resolve_rel(report_rel)
    demo_path = _resolve_rel(demo_rel)
    bundle = load_demo_bundle(report_dir=report_path, demo_data_dir=demo_path, allow_mock_fallback=True)

    with st.sidebar:
        st.markdown("---")
        st.markdown("#### TRẠNG THÁI DỮ LIỆU")
        _render_sidebar_file_status(report_path, demo_path)

    gpu_time_txt = "—"
    if bundle.accuracy_df is not None and "seconds" in bundle.accuracy_df.columns and not bundle.accuracy_df.empty:
        total_sec = float(bundle.accuracy_df["seconds"].fillna(0).sum())
        if total_sec > 0:
            gpu_time_txt = _format_duration(total_sec)

    dot_cls = "dot-mock" if bundle.is_mock else "dot-real"
    src_txt = "MOCK DATA (DEV)" if bundle.is_mock else f"REAL · {'Local Dev' if report_rel.startswith('local/') else 'Official'} ({report_rel})"
    st.markdown(
        f'<div class="top-status-bar">'
        f'<div class="meta-pill"><span class="{dot_cls}">● {html.escape(src_txt)}</span> · Offline Replay</div>'
        f'<div class="meta-pill">Qwen2.5 Base · 4-bit NF4 · Greedy · GPU: <strong>{html.escape(gpu_time_txt)}</strong></div>'
        f"</div>",
        unsafe_allow_html=True,
    )

    tab1, tab2, tab3, tab4 = st.tabs([
        "01 · Tổng hợp chỉ số",
        "02 · So sánh trực tiếp",
        "03 · Góc nhìn TV2 (CSQA)",
        "04 · Thử câu hỏi mới (Live Q&A)",
    ])
    with tab1:
        _render_tab1(bundle)
    with tab2:
        _render_tab2(bundle)
    with tab3:
        _render_tab3(bundle)
    with tab4:
        _render_tab4_live()


if __name__ == "__main__":
    main()
