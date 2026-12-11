"""Offline 5-minute defense demo for CK_HTTM (Chain-of-Thought on Qwen2.5 Base).

Run:
    streamlit run demo/app.py
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from demo.charts import plot_scaling_chart
from demo.data_loader import DEFAULT_DEMO_DATA_DIR, DEFAULT_REPORT_DIR, DemoBundle, load_demo_bundle

st.set_page_config(
    page_title="CK_HTTM — Chain-of-Thought Reproduction Demo",
    page_icon="🧠",
    layout="wide",
)


def _render_mock_banner(bundle: DemoBundle) -> None:
    if bundle.is_mock:
        st.error(
            "🚨 **CẢNH BÁO: ĐANG DÙNG DỮ LIỆU MẪU (MOCK)** — "
            "Chưa tìm thấy dữ liệu thật tại `team_report/report/` hoặc `demo/data/`. "
            "**TUYỆT ĐỐI KHÔNG** dùng số liệu này để báo cáo hay bảo vệ!",
            icon="🚨",
        )


def _render_missing_warnings(bundle: DemoBundle) -> None:
    if bundle.missing_files:
        st.warning(
            "Một số file dữ liệu chưa tồn tại (các mục còn lại vẫn hoạt động bình thường): "
            + ", ".join(f"`{Path(p).name}`" for p in bundle.missing_files)
        )


def _lookup_group_stats(bundle: DemoBundle, bench: str, model: str) -> str:
    """Return statistical counterbalance text from accuracy_completion.csv."""
    df = bundle.accuracy_df
    if df is None or df.empty:
        return "Xu hướng chung xem Tab 1 (chưa có bảng accuracy_completion.csv)."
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
        f"**{bench.upper()} ({model}) — Std {s_acc:.1f}% → CoT {c_acc:.1f}%** (n = {n_val}/{planned})."
    )


def _render_side_by_side(sample: dict[str, Any], bundle: DemoBundle, manual_n: int, story: str = "") -> None:
    st.caption(f"ℹ️ {_lookup_group_stats(bundle, sample['bench'], sample['model'])}")
    if story:
        st.info(f"**Điểm nhấn:** {story}")

    st.markdown(f"**Câu hỏi (`{sample['sample_id']}` | `{sample['bench']}` | `{sample['model']}`):**")
    st.write(sample.get("question", ""))
    st.markdown(f"**Nhãn đúng (Gold):** `{sample.get('gold', '')}`")

    col_std, col_cot = st.columns(2)
    with col_std:
        ok = bool(sample.get("std_correct"))
        badge = "✅ ĐÚNG" if ok else "❌ SAI"
        trunc = " · ⚠️ Truncated" if sample.get("std_truncated") else ""
        st.subheader(f"Standard Prompting — {badge}{trunc}")
        st.code(sample.get("std_raw") or "(trống)", language="text")
        st.markdown(f"**Trích xuất `extract()`:** `{sample.get('std_pred')}`")

    with col_cot:
        ok = bool(sample.get("cot_correct"))
        badge = "✅ ĐÚNG" if ok else "❌ SAI"
        trunc = " · ⚠️ Truncated" if sample.get("cot_truncated") else ""
        st.subheader(f"Chain-of-Thought — {badge}{trunc}")
        st.code(sample.get("cot_raw") or "(trống)", language="text")
        st.markdown(f"**Trích xuất `extract()`:** `{sample.get('cot_pred')}`")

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
            or "format" in str(s.get("cot_status", "")).lower()
            or "format" in str(s.get("std_status", "")).lower()
        ]
    return out


def _render_tab1(bundle: DemoBundle) -> None:
    _render_mock_banner(bundle)
    st.header("Tab 1 — Tổng quan thực nghiệm (Team Overview)")

    if bundle.accuracy_df is None or bundle.accuracy_df.empty:
        st.warning("Thiếu file `accuracy_completion.csv` — không thể vẽ biểu đồ scaling và bảng tổng hợp.")
        return

    benches = sorted(bundle.accuracy_df["bench"].astype(str).unique().tolist())
    default_idx = benches.index("gsm8k") if "gsm8k" in benches else 0
    c1, c2 = st.columns([2, 1])
    with c1:
        selected_bench = st.selectbox("Chọn benchmark hiển thị đường cong scaling:", benches, index=default_idx)
    with c2:
        show_palm = st.checkbox("Hiện đường tham chiếu PaLM (8B/62B/540B)", value=True)

    fig = plot_scaling_chart(bundle.accuracy_df, selected_bench, show_palm_ref=show_palm, is_mock=bundle.is_mock)
    st.pyplot(fig, clear_figure=True)

    # Accuracy completion table upfront (with n / planned warning)
    st.subheader("Bảng tiến độ & Độ chính xác (`accuracy_completion.csv`)")
    df_disp = bundle.accuracy_df.copy()
    if {"n", "planned"}.issubset(df_disp.columns):
        df_disp["tien_do"] = df_disp["n"].astype(str) + " / " + df_disp["planned"].astype(str)
        incomplete = df_disp[df_disp["n"] < df_disp["planned"]]
        if not incomplete.empty:
            st.warning(
                f"⚠️ Có **{len(incomplete)} cấu hình chưa chạy đủ mẫu planned** "
                "(được đánh dấu rõ ở cột `tien_do` và `complete = False`)."
            )
    st.dataframe(df_disp, use_container_width=True, hide_index=True)

    # 3 secondary tables tucked inside expanders for Q&A (keeps 45s demo clean)
    with st.expander("Chi tiết Q&A — So sánh ghép cặp (`paired_comparison.csv`: Paired CI & McNemar)"):
        if bundle.paired_df is not None:
            st.dataframe(bundle.paired_df, use_container_width=True, hide_index=True)
        else:
            st.warning("Thiếu file `paired_comparison.csv`.")

    with st.expander("Chi tiết Q&A — Sụt giảm Symbolic In-domain → OOD (`symbolic_ood_drop.csv`)"):
        if bundle.ood_df is not None:
            st.dataframe(bundle.ood_df, use_container_width=True, hide_index=True)
        else:
            st.warning("Thiếu file `symbolic_ood_drop.csv`.")

    with st.expander("Chi tiết Q&A — Hậu xử lý External Calculator trên GSM8K (`calculator/accuracy.csv`)"):
        if bundle.calculator_df is not None:
            st.dataframe(bundle.calculator_df, use_container_width=True, hide_index=True)
        else:
            st.warning("Thiếu file `calculator/accuracy.csv`.")


def _render_tab2(bundle: DemoBundle) -> None:
    _render_mock_banner(bundle)
    st.header("Tab 2 — So sánh trực tiếp từ Log (Side-by-Side Sample Inspector)")

    if not bundle.samples:
        st.warning("Thiếu file `samples.jsonl` — không có mẫu log để hiển thị.")
        return

    manual_n = int(bundle.pinned.get("manual_error_annotation_n", 0))
    mode = st.radio(
        "Chế độ xem:",
        ["Ca ghim sẵn (1-click cho Demo)", "Lọc tự do từ toàn bộ Log (cho Q&A)"],
        horizontal=True,
    )

    if mode.startswith("Ca ghim"):
        pinned_list = bundle.pinned.get("tab2_pinned", [])
        if not pinned_list:
            st.warning("Chưa có danh sách `tab2_pinned` trong `pinned.json`. Chuyển sang chế độ lọc tự do.")
            return
        labels = [p["label"] for p in pinned_list]
        chosen_label = st.selectbox("Chọn ca ghim sẵn:", labels)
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
            st.warning(f"Không tìm thấy mẫu `{chosen['sample_id']}` ({chosen['model']}) trong `samples.jsonl`.")
            return
        _render_side_by_side(match, bundle, manual_n, story=chosen.get("story", ""))
    else:
        benches = ["Tất cả"] + sorted({s["bench"] for s in bundle.samples})
        models = ["Tất cả"] + sorted({s["model"] for s in bundle.samples})
        c1, c2, c3 = st.columns(3)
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
        if not filtered:
            st.info(f"Hiện **0 / 0** ca thỏa bộ lọc `{st_sel}`.")
            return
        idx = st.number_input("Chọn số thứ tự ca:", min_value=1, max_value=len(filtered), value=1, step=1)
        st.markdown(f"**Hiện {int(idx)} / {len(filtered)} ca `{st_sel}`** *(Nhãn `error_type`: nhóm gán thủ công, n = {manual_n} mẫu)*")
        _render_side_by_side(filtered[int(idx) - 1], bundle, manual_n)


def _render_tab3(bundle: DemoBundle) -> None:
    _render_mock_banner(bundle)
    st.header("Tab 3 — Góc nhìn TV2: CommonsenseQA (CSQA)")

    st.caption(
        "Điểm khớp bài báo gốc (Wei et al., 2022 — Section 4 & Table 4): trên CSQA, mức cải thiện CoT khá nhỏ "
        "(PaLM 540B: 78.1% → 79.9%, +1.8%). Do đó gain nhỏ trên Qwen2.5 Base phản ánh đúng đặc thù tác vụ trắc nghiệm kiến thức."
    )

    if bundle.accuracy_df is not None and not bundle.accuracy_df.empty:
        fig = plot_scaling_chart(bundle.accuracy_df, "commonsenseqa", show_palm_ref=True, is_mock=bundle.is_mock)
        st.pyplot(fig, clear_figure=True)
    else:
        st.warning("Thiếu `accuracy_completion.csv` để vẽ biểu đồ scaling CSQA.")

    st.subheader("Cặp bất đồng tiêu biểu & Bảng đối chiếu lựa chọn A–E")
    csqa_samples = [s for s in bundle.samples if s["bench"].lower() == "commonsenseqa"]
    if not csqa_samples:
        st.warning("Chưa có mẫu `commonsenseqa` trong `samples.jsonl`.")
        return

    manual_n = int(bundle.pinned.get("manual_error_annotation_n", 0))
    pinned_csqa = bundle.pinned.get("tab3_pinned", [])
    chosen_sample: dict[str, Any] | None = None
    story = ""

    if pinned_csqa:
        lbl = st.selectbox("Chọn ca CSQA ghim sẵn (1-click):", [p["label"] for p in pinned_csqa])
        p_item = next(p for p in pinned_csqa if p["label"] == lbl)
        story = p_item.get("story", "")
        chosen_sample = next(
            (s for s in csqa_samples if s["sample_id"] == p_item["sample_id"] and s["model"].upper() == p_item["model"].upper()),
            csqa_samples[0],
        )
    else:
        idx = st.number_input("Chọn mẫu CSQA:", min_value=1, max_value=len(csqa_samples), value=1, step=1)
        chosen_sample = csqa_samples[int(idx) - 1]

    # Option mapping table A-E <-> text
    options = chosen_sample.get("options") or {}
    if options:
        gold = str(chosen_sample.get("gold", "")).upper()
        std_p = str(chosen_sample.get("std_pred") or "").upper()
        cot_p = str(chosen_sample.get("cot_pred") or "").upper()
        rows = []
        for k in ["A", "B", "C", "D", "E"]:
            if k in options:
                tags = []
                if k == gold:
                    tags.append("⭐ GOLD")
                if k == std_p:
                    tags.append("Standard chọn")
                if k == cot_p:
                    tags.append("CoT chọn")
                rows.append({"Nhãn": f"({k.lower()})", "Nội dung lựa chọn (Option Text)": options[k], "Đánh dấu": " | ".join(tags)})
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    _render_side_by_side(chosen_sample, bundle, manual_n, story=story)


def main() -> None:
    with st.sidebar:
        st.title("⚙️ Cấu hình Demo")
        report_dir = st.text_input("Thư mục report CSV:", value=str(DEFAULT_REPORT_DIR))
        demo_data_dir = st.text_input("Thư mục samples/pinned:", value=str(DEFAULT_DEMO_DATA_DIR))
        st.markdown("---")
        st.markdown("**Chế độ chạy:** `100% Offline Replay`")
        st.markdown("**Kịch bản 2p30s:** `Tab 1 → Tab 2 → Tab 3` (1 người cầm chuột).")

    bundle = load_demo_bundle(report_dir=report_dir, demo_data_dir=demo_data_dir, allow_mock_fallback=True)
    with st.sidebar:
        st.caption(f"Nguồn dữ liệu: `{bundle.source_label}`")

    _render_missing_warnings(bundle)

    tab1, tab2, tab3 = st.tabs([
        "1️⃣ Tổng quan thực nghiệm (Team)",
        "2️⃣ So sánh trực tiếp từ Log",
        "3️⃣ Góc nhìn TV2 (CommonsenseQA)",
    ])
    with tab1:
        _render_tab1(bundle)
    with tab2:
        _render_tab2(bundle)
    with tab3:
        _render_tab3(bundle)


if __name__ == "__main__":
    main()
