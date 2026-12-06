# Nhật ký Thực nghiệm & Khung Phân tích Chênh lệch (Experiment Log & Gap Analysis)

> Dùng file này để ghi chép lại **mọi lần chạy thực nghiệm** của 3 thành viên và tổng hợp bằng chứng cho phần **4.1 Discussion** trong báo cáo IMRaD.

---

## 1. Nhật ký các lượt chạy thực nghiệm (Run Log)

| Run ID | Ngày | Phụ trách | Mô hình & Provider | Benchmark | Mode / Setting | N mẫu | Acc (%) | Thời gian (s) | Ghi chú / Bất thường |
| :---: | :---: | :---: | :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| R01 | `YYYY-MM-DD` | TV1 | `[TBD]` | GSM8K | standard (8-shot) | 200 | `TBD` | `TBD` | |
| R02 | `YYYY-MM-DD` | TV1 | `[TBD]` | GSM8K | cot (8-shot) | 200 | `TBD` | `TBD` | |
| R03 | `YYYY-MM-DD` | TV1 | `[TBD]` | GSM8K | cot + ext. calc | 200 | `TBD` | `TBD` | |
| R04 | `YYYY-MM-DD` | TV2 | `[TBD]` | StrategyQA | standard vs cot | 200 | `TBD` | `TBD` | |
| R05 | `YYYY-MM-DD` | TV2 | `[TBD]` | GSM8K | Ablations (3 modes) | 100 | `TBD` | `TBD` | |
| R06 | `YYYY-MM-DD` | TV3 | `[TBD]` | Last Letter / Coin Flip | ID (2) vs OOD (3, 4) | 200 | `TBD` | `TBD` | |

---

## 2. Khung Phân tích Nguyên nhân Chênh lệch (Nhóm vs Bài báo gốc Wei et al., 2022)

Điền bằng chứng định lượng vào bảng dưới đây ngay khi có kết quả chạy thật:

| Nhóm nguyên nhân | Chênh lệch quan sát được ($\Delta_{\text{gap}}$) | Bằng chứng từ log thực nghiệm của nhóm | Giải thích khoa học đưa vào mục Discussion |
| :--- | :--- | :--- | :--- |
| **1. Quy mô tham số & Thế hệ mô hình** | `[TBD: vd model 7B đạt cao hơn LaMDA 137B / thấp hơn PaLM 540B]` | `[TBD]` | Các mô hình 2024–2026 được huấn luyện với token gấp nhiều lần Chinchilla-optimal, giàu dữ liệu toán/code và có instruction-tuning, làm dịch chuyển ngưỡng nổi (*emergent threshold*) xuống dưới 10B. |
| **2. Hiệu ứng Instruction-Tuning lên Baseline** | `[TBD: vd Standard Prompting của nhóm cao hơn PaLM 540B Standard]` | `[TBD]` | Model instruct hiện đại thường có xu hướng tự giải thích hoặc tuân thủ suy luận tốt hơn base LM 2022, khiến khoảng cách $\Delta_{\text{CoT}}$ có thể nhỏ hơn dù độ chính xác tuyệt đối cao. |
| **3. Nguy cơ Rò rỉ Dữ liệu (Data Contamination)** | `[TBD: vd GSM8K/CSQA cao bất thường so với Symbolic tổng hợp]` | `[TBD]` | So sánh trực tiếp giữa tập công khai cũ (GSM8K, CSQA) và tập Symbolic sinh mới hoàn toàn (`src/symbolic_data.py` — không thể bị rò rỉ); liên hệ phương pháp phân tích contamination trong bài báo cơ sở Brown et al. (2020, Sec. 4). |
| **4. Kích thước tập con (Sampling Variance)** | `[TBD: sai số chuẩn ±X%]` | `[TBD]` | Với $N=200$, sai số chuẩn tối đa $\text{SE} \le \sqrt{0.25/200} \approx 3.5\%$. |
| **5. Định dạng đầu ra & Answer Parser** | `[TBD: X mẫu đúng logic nhưng parser không bắt được]` | `[TBD]` | Mô hình hiện đại hay xuất LaTeX (`\boxed{9}`), markdown đậm (`**9**`), hoặc lời mở đầu dài làm cắt cụt ở `max_tokens=256`. |
