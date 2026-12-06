# Phân công công việc cho Nhóm 3 Thành viên

> **Mục tiêu kép:** (1) Đảm bảo mỗi thành viên có dấu vết **commit GitHub** rõ ràng trên các module/notebook riêng; (2) Trong buổi thi **15 phút** (10 phút slide + 5 phút demo & Q&A), mỗi thành viên đều trình bày và demo được chính phần mình triển khai.

## 1. Bảng phân công tổng thể

| Thành viên | Nhánh Git đề xuất | Code & Notebook sở hữu | Thực nghiệm phụ trách | Phần báo cáo IMRaD | Vai trò khi thi (15 phút) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **TV1 — [Điền tên]**<br>*(Arithmetic & Core Pipeline)* | `feat/tv1-arithmetic` | - `src/llm_client.py`<br>- `src/prompts.py`<br>- `src/evaluator.py`<br>- `notebooks/01_tv1_arithmetic_reasoning.ipynb` | - **Standard Few-Shot (Brown et al., 2020)** vs **CoT (Wei et al., 2022)** vs **CoT + External Calculator**.<br>- Tập: **GSM8K**, **SVAMP**, **MAWPS-MultiArith**.<br>- Quét 2–3 kích thước mô hình để vẽ đường cong scaling (Emergent Ability). | - Abstract & Introduction<br>- Method (khung toán học chung + Arithmetic)<br>- Results & Discussion (Arithmetic) | **3.5p slide:** Bối cảnh nối từ bài Few-Shot sang CoT, phương pháp, kết quả Arithmetic.<br>**1.5p demo:** Chạy live Standard (sai) vs CoT (đúng) trên GSM8K. |
| **TV2 — [Điền tên]**<br>*(Commonsense, Ablation & Robustness)* | `feat/tv2-commonsense-ablation` | - Bổ sung loader/eval cho Commonsense<br>- `notebooks/02_tv2_commonsense_and_ablation.ipynb` | - **Commonsense Reasoning:** CSQA, StrategyQA (và/hoặc Sports Understanding).<br>- **Ablation Study (Fig. 5):** *Equation only*, *Variable compute (`...`)*, *CoT after answer*.<br>- **Robustness (Fig. 6 & Fig. 11):** Annotator A/B/C (Tables 20/29/30) và thay đổi số shot $K \in \{1, 2, 4, 8\}$. | - Method (Commonsense + thiết kế Ablation/Robustness)<br>- Results & Discussion (Commonsense + Ablation/Robustness) | **3.5p slide:** Kết quả Commonsense, biểu đồ Ablation 5 biến thể & độ nhạy prompt.<br>**1.5p demo:** So sánh trực tiếp output giữa 3 biến thể Ablation & CoT. |
| **TV3 — [Điền tên]**<br>*(Symbolic OOD, Error Analysis & Tổng hợp)* | `feat/tv3-symbolic-comparison` | - `src/symbolic_data.py`<br>- `scripts/generate_comparison_table.py`<br>- `notebooks/03_tv3_symbolic_ood_and_error_analysis.ipynb`<br>- `results/` & `docs/experiment_log_and_gap.md` | - **Symbolic Reasoning (Section 5):** *Last Letter Concatenation* & *Coin Flip* — **In-domain (2 bước) vs OOD (3, 4 bước)**.<br>- **Error Analysis (Appendix D.2):** Phân loại thủ công 30–50 mẫu sai GSM8K vào 4 nhóm lỗi.<br>- Tổng hợp bảng đối chiếu toàn diện với bài báo gốc. | - Method (Symbolic OOD + khung Error Analysis)<br>- Results (Symbolic + Error Analysis + Bảng đối chiếu tổng hợp)<br>- Discussion (diễn giải chênh lệch gốc vs tái lập) + Appendix | **3p slide:** Kết quả Symbolic OOD, Error Analysis, đối chiếu gốc vs tái lập & nguyên nhân chênh lệch.<br>**2p demo & Q&A:** Demo OOD 4 bước và giải đáp Q&A tổng hợp. |

---

## 2. Quy ước Git để GV dễ theo dõi tiến trình
1. Mỗi thành viên tạo nhánh riêng từ `main`:
   ```bash
   git checkout -b feat/tv1-arithmetic
   ```
2. Commit theo từng mốc nhỏ có ý nghĩa (tránh dồn 1 commit khổng lồ vào ngày cuối):
   - `feat(tv1): implement GSM8K subset loader and greedy inference`
   - `exp(tv1): run standard vs CoT on Qwen2.5-7B GSM8K`
   - `feat(tv2): add equation-only and variable-compute ablations`
   - `exp(tv3): add 50-sample GSM8K error analysis classification`
3. Merge vào `main` qua Pull Request (có mô tả ngắn kết quả/số liệu ở PR) để lịch sử GitHub minh bạch.

---

## 3. Lịch trình gợi ý đến hạn nộp (20h ngày 13/12)
- **Ngày 1–2:** Chốt mô hình LLM/API & tài nguyên trong `configs/reproduced_setting.yaml`, chạy smoke test cả 3 notebook.
- **Ngày 3–4:** TV1, TV2, TV3 chạy song song thực nghiệm chính, lưu JSON vào `results/`.
- **Ngày 5:** TV3 chạy `scripts/generate_comparison_table.py`, chốt Error Analysis và bảng đối chiếu gốc vs tái lập.
- **Ngày 6:** Hoàn thiện báo cáo IMRaD (12–15 trang trên Word Template của GV) + Slide 10 phút + chạy thử demo 5 phút.
- **Trước 20h ngày 13/12:** Share GitHub cho `ninhkhanhduy@gmail.com`, chuẩn bị sẵn thư mục nộp `XX/` (báo cáo, slide, `github_link.txt` — **không** bỏ mã nguồn vào thư mục này), in bản cứng.
