# Dàn khung Báo cáo Cuối kỳ chuẩn IMRaD (12–15 trang + Appendix ≤ 20 trang)

> **Đề tài thực nghiệm:** Tái lập và Đánh giá Thực nghiệm Phương pháp *Chain-of-Thought Prompting* (Wei et al., 2022) so với *Standard Few-Shot Prompting* (Brown et al., 2020) trên các Mô hình Ngôn ngữ Lớn Mở.  
> **Định dạng nộp cuối:** Chuyển toàn bộ nội dung sang **Microsoft Word Template** của giảng viên.  
> **Nguyên tắc sống còn:** **KHÔNG** viết kiểu dịch/tóm tắt lại bài báo gốc. Mọi mục đều viết theo góc nhìn **những gì nhóm đã đặt vấn đề, thiết lập, chạy thực nghiệm, đo đạc và lý giải chênh lệch**.

---

## 0. Bảng phân bổ số trang tổng thể (Mục tiêu: 12–15 trang phần chính)

| Phần IMRaD | Tiểu mục chính | Số trang dự kiến | Phụ trách | Ghi chú định mức |
| :--- | :--- | :---: | :---: | :--- |
| **Title & Abstract** | Tiêu đề, Tác giả, Tóm tắt (IMRaD thu nhỏ 200–250 từ), Keywords | **0.5 – 1.0 trang** | TV1 (chủ trì) + cả nhóm | Phải nêu con số thực nghiệm chính của nhóm. |
| **1. Introduction** | Bối cảnh (nối từ Few-Shot Learners), Khoảng trống suy luận, Câu hỏi nghiên cứu (RQ1–RQ4) & Đóng góp thực nghiệm của nhóm | **2.0 – 2.5 trang** | TV1 | Không kể lan man lịch sử NLP; đi thẳng vào nút thắt của Few-Shot và bài toán tái lập. |
| **2. Methods** | Khung toán học cốt lõi (**7 công thức**), Thiết lập thực nghiệm nhóm vs bài báo gốc, Tập dữ liệu, Thiết kế Ablation/Robustness & Error Analysis | **3.5 – 4.0 trang** | TV1 + TV2 + TV3 | Giữ đúng **5–10 công thức** quan trọng nhất; công thức phụ & full prompts đẩy sang Appendix. |
| **3. Results** | Kết quả Arithmetic (+ Scaling & Ext. Calc), Commonsense, Ablation/Robustness, Symbolic (In-domain vs OOD), Error Analysis & **Bảng đối chiếu tổng hợp** | **3.5 – 4.5 trang** | TV1 + TV2 + TV3 | Trình bày khách quan số liệu, biểu đồ, bảng đối chiếu; chưa bàn luận sâu nguyên nhân. |
| **4. Discussion & Conclusion** | Diễn giải chênh lệch giữa kết quả nhóm và bài báo gốc, Hạn chế (Threats to Validity), Kết luận & Hướng phát triển | **2.0 – 2.5 trang** | TV3 (chủ trì) + TV1 + TV2 | Phần ăn điểm nhất: giải thích *tại sao* kết quả nhóm cao hơn/thấp hơn bài báo gốc. |
| **References** | Tài liệu tham khảo (APA/IEEE theo Word Template) | **0.5 – 1.0 trang** | Cả nhóm | Tối thiểu 12–18 tài liệu gốc (Brown 2020, Wei 2022, Cobbe 2021, Patel 2021, Talmor 2019, Geva 2021...). |
| **TỔNG PHẦN CHÍNH** | | **12.0 – 15.0 trang** | | Nếu vượt 15 trang: chuyển bảng chi tiết/ví dụ đầu ra sang Appendix. |
| **Appendix (Phụ lục)** | Full Prompts (Tables 20–30), Log ví dụ đúng/sai, Bảng kết quả từng seed/subset, Chi tiết phần cứng & chi phí | **≤ 20 trang** *(khuyến nghị 5–10 trang)* | TV3 tổng hợp | Nếu tổng báo cáo > 15 trang: **đóng bìa mềm** bản cứng khi thi. |

---

## ⚠️ Cảnh báo lỗi bị trừ điểm (Viết sai vs Viết đúng chuẩn IMRaD)

| ❌ Cách viết SAI (Mô tả lại bài báo gốc — điểm thấp) | ✅ Cách viết ĐÚNG (Báo cáo thực nghiệm IMRaD của nhóm) |
| :--- | :--- |
| *"Bài báo Wei et al. (2022) gồm 8 phần. Trong phần 3, tác giả chạy PaLM 540B trên GSM8K đạt 56.9%..."* | *"Nhằm kiểm chứng tính tái lập của CoT trên mô hình mở có tài nguyên hạn chế, nhóm tiến hành đánh giá [Tên Model] (1.5B, 7B, 14B) trên tập con 200 mẫu GSM8K, thu được độ chính xác tăng từ [TBD]% (Standard) lên [TBD]% (CoT)."* |
| Chép lại toàn bộ hình vẽ và bảng của bài báo gốc mà không có số liệu của nhóm. | Mọi bảng/biểu đồ đều đặt **kết quả thực nghiệm của nhóm** cạnh **số liệu tham chiếu của bài báo gốc**, tính rõ $\Delta_{\text{CoT}}$ và $\Delta_{\text{gap}}$. |
| Nêu kết quả thấp hơn bài báo gốc rồi bỏ qua không giải thích. | Phân tích định lượng 5 nhóm nguyên nhân (quy mô tham số, instruction-tuning thế hệ mới, kích thước subset, parser/external calculator, định dạng prompt). |

---

## 1. Title & Abstract (0.5 – 1.0 trang) — `[TV1]`
- **Tiêu đề gợi ý:** *Đánh giá Thực nghiệm và Tái lập Phương pháp Chain-of-Thought Prompting trên các Bài toán Suy luận Đa bước với Mô hình Ngôn ngữ Lớn Mở*
- **Abstract (1 đoạn duy nhất ~220 từ theo đúng 4 câu IMRaD):**
  1. *Introduction (1–2 câu):* Standard Few-Shot Prompting (Brown et al., 2020) cho hiệu năng tốt ở tác vụ ngôn ngữ tổng quát nhưng suy giảm mạnh trên suy luận đa bước; Chain-of-Thought (CoT) Prompting (Wei et al., 2022) giải quyết vấn đề này bằng chuỗi bước suy luận trung gian nhưng báo cáo rằng năng lực này chỉ nổi lên ở quy mô ~100B tham số.
  2. *Methods (2 câu):* Nhóm tái lập thực nghiệm trên 3 trục (Arithmetic, Commonsense, Symbolic In-domain/OOD) cùng nghiên cứu Ablation/Robustness và Error Analysis bằng các mô hình `[TBD: liệt kê tên & kích thước]` dưới thiết lập greedy decoding và bộ exemplars gốc.
  3. *Results (2 câu):* Kết quả cho thấy CoT cải thiện độ chính xác trên GSM8K từ `[TBD]%` lên `[TBD]%` ($\Delta = +[\text{TBD}]$ điểm phần trăm), vượt trội các biến thể ablation và duy trì khái quát hóa độ dài OOD ở mức `[TBD]%`.
  4. *Discussion (1 câu):* Nhóm đối chiếu trực tiếp với PaLM 540B / GPT-3 175B và chỉ ra rằng khác biệt về thế hệ pretraining/instruction-tuning và kích thước tập đánh giá là nguyên nhân chính tạo ra chênh lệch so với ngưỡng nổi ~100B của bài báo gốc.

---

## 2. Introduction (2.0 – 2.5 trang) — `[TV1]`
- **1.1. Bối cảnh và điểm xuất phát từ bài báo cơ sở (0.7 trang):**
  - Tóm gọn bước chuyển từ fine-tuning sang *In-Context Few-Shot Learning* của GPT-3 (Brown et al., 2020 — bài báo nhóm đã trình bày trước đó).
  - Nêu rõ hạn chế thực tế của Standard Few-Shot: đường cong scaling phẳng (flat scaling curve) trên các bài toán suy luận số học đa bước, suy luận thường thức nhiều chặng và thao tác ký hiệu.
- **1.2. Đặt vấn đề tái lập trong bối cảnh tài nguyên hạn chế (0.8 trang):**
  - Bài báo nâng cao (Wei et al., 2022) dùng các mô hình độc quyền khổng lồ (PaLM 540B, LaMDA 137B, GPT-3 175B trên TPU v3/v4) — không khả thi để sinh viên/phòng thí nghiệm nhỏ tái lập nguyên bản.
  - Câu hỏi trung tâm: *Khi thay thế bằng các mô hình ngôn ngữ lớn mở (open-weight LLMs) quy mô nhỏ–vừa hiện đại và tập con có kiểm soát, các phát hiện cốt lõi của CoT có còn giữ nguyên không, và khác biệt ở đâu?*
- **1.3. Câu hỏi nghiên cứu (Research Questions) & Đóng góp của nhóm (0.5 – 1.0 trang):**
  - **RQ1 (Hiệu quả & Scaling):** CoT có cải thiện rõ rệt so với Standard Few-Shot trên Arithmetic và Commonsense ở quy mô mô hình nhóm tiếp cận được không? Ngưỡng nổi (*emergent threshold*) dịch chuyển thế nào?
  - **RQ2 (Cơ chế & Ablation):** Cải thiện đến từ lập luận ngôn ngữ tự nhiên từng bước hay chỉ từ tăng số token tính toán (`variable compute`) / công thức trần (`equation only`) / kích hoạt tri thức (`CoT after answer`)?
  - **RQ3 (Khái quát độ dài OOD):** CoT có giúp mô hình khái quát từ 2 bước (in-domain) sang 3–4 bước (OOD) trên bài toán Symbolic không?
  - **RQ4 (Chẩn đoán lỗi & Chênh lệch):** Phân bố lỗi của mô hình nhóm khác gì so với phân tích lỗi của LaMDA 137B / PaLM 62B trong bài báo gốc?

---

## 3. Methods (3.5 – 4.0 trang) — `[TV1 + TV2 + TV3]`

### 2.1. Khung toán học cốt lõi (Giữ đúng **7 công thức** — nằm trong giới hạn 5–10 công thức) — `[TV1]`

1. **Mô hình hóa ngôn ngữ tự hồi quy (Autoregressive LM — Brown et al., 2020):**
   $$P_\theta(y \mid x) = \prod_{t=1}^{T} P_\theta(y_t \mid x, y_{<t})$$
2. **Standard Few-Shot Prompting (Baseline — Brown et al., 2020):**
   Với tập $K$ ví dụ minh họa $C_{\text{std}} = \{(x_i, a_i)\}_{i=1}^{K}$, mô hình sinh trực tiếp đáp án $a$:
   $$\hat{a}_{\text{std}} = \arg\max_{a} P_\theta(a \mid C_{\text{std}}, x)$$
3. **Chain-of-Thought Prompting (Wei et al., 2022):**
   Mở rộng mỗi exemplar thành bộ ba $C_{\text{CoT}} = \{(x_i, r_i, a_i)\}_{i=1}^{K}$ trong đó $r_i$ là chuỗi bước suy luận trung gian. Xác suất đáp án được biên hóa (marginalize) qua chuỗi suy luận $r$:
   $$P_\theta(a \mid C_{\text{CoT}}, x) = \sum_{r} P_\theta(a \mid C_{\text{CoT}}, x, r)\, P_\theta(r \mid C_{\text{CoT}}, x)$$
4. **Giải mã tham lam (Greedy Decoding) được dùng trong thực nghiệm:**
   $$(\hat{r}, \hat{a}) = \arg\max_{(r, a)} \prod_{t=1}^{|r|+|a|} P_\theta(y_t \mid C_{\text{CoT}}, x, y_{<t}) \quad (\tau = 0)$$
5. **Độ chính xác / Tỷ lệ giải đúng (Solve Rate / Exact-Match Accuracy):**
   $$\text{Acc}(D) = \frac{1}{|D|} \sum_{j=1}^{|D|} \mathbb{I}\!\left(\text{Norm}(\hat{a}_j) = \text{Norm}(a_j^*)\right) \times 100\%$$
6. **Độ lợi tuyệt đối của CoT so với Standard Few-Shot ($\Delta_{\text{CoT}}$):**
   $$\Delta_{\text{CoT}} = \text{Acc}_{\text{CoT}} - \text{Acc}_{\text{Std}}$$
7. **Độ chênh lệch giữa kết quả tái lập và bài báo gốc ($\Delta_{\text{gap}}$):**
   $$\Delta_{\text{gap}} = \text{Acc}_{\text{Repro}} - \text{Acc}_{\text{Orig}}$$

*(Các chi tiết định dạng prompt, regex trích xuất đáp án, thuật toán External Calculator đưa sang Appendix B.)*

### 2.2. Đối chiếu Thiết lập Thực nghiệm: Bài báo gốc vs Nhóm tái lập (0.8 trang) — `[TV1]`

**Bảng 1: So sánh thiết lập thực nghiệm giữa bài báo gốc và cài đặt của nhóm**

| Tiêu chí thiết lập | Bài báo gốc (Wei et al., 2022) | Thiết lập tái lập của nhóm | Lý do điều chỉnh |
| :--- | :--- | :--- | :--- |
| **Mô hình LLM** | PaLM (8B, 62B, 540B), LaMDA (420M–137B), GPT-3 (350M–175B), UL2 20B, Codex | `[TBD: vd Qwen2.5 1.5B, 7B, 14B / Llama-3 ...]` | Mô hình gốc độc quyền/ngừng cấp phép và vượt quá phần cứng sinh viên. |
| **Phần cứng / API** | TPU v3 (64 chips), TPU v4 (192 chips), OpenAI API | `[TBD: Colab T4 / Ollama / Groq API...]` | Phù hợp tài nguyên nhóm tiếp cận được. |
| **Decoding** | Greedy (`temperature = 0`), không fine-tuning | Greedy (`temperature = 0`), không fine-tuning | Giữ nguyên 100% để đảm bảo công bằng. |
| **Số lượng mẫu test** | GSM8K (1,319), SVAMP (1,000), MultiArith (600)... | `[TBD: 200 mẫu/tập, lấy mẫu cố định seed=42]` | Giảm chi phí/thời gian suy luận mà vẫn đảm bảo độ tin cậy thống kê. |
| **Bộ exemplars** | Tables 20–30 (8-shot MWP, 7-shot CSQA, 6-shot StrategyQA...) | Giữ nguyên 100% exemplars gốc (`src/prompts.py`) | Loại trừ nhiễu do viết lại prompt. |

### 2.3. Tập dữ liệu và Giao thức Đánh giá 3 trục (1.2 trang)
- **Arithmetic (`[TV1]`):** GSM8K, SVAMP, MAWPS-MultiArith; quy trình trích xuất số cuối & hậu xử lý `+ ext. calc` bằng bộ đánh giá biểu thức AST an toàn (`src/evaluator.py`).
- **Commonsense & Ablation/Robustness (`[TV2]`):** CSQA, StrategyQA, Sports Understanding; mô tả 3 biến thể Ablation (`equation_only`, `variable_compute`, `cot_after_answer`) và 2 phép thử Robustness (Annotator A/B/C; quét $K \in \{1, 2, 4, 8\}$).
- **Symbolic OOD & Error Analysis (`[TV3]`):** Quy trình sinh dữ liệu tổng hợp `Last Letter Concatenation` & `Coin Flip` (In-domain 2 bước vs OOD 3, 4 bước với `seed=42`); khung phân loại 4 nhóm lỗi theo Appendix D.2 trên 30–50 mẫu sai GSM8K.

---

## 4. Results (3.5 – 4.5 trang) — `[TV1 + TV2 + TV3]`

> **Lưu ý:** Chạy `python scripts/generate_comparison_table.py` sau khi điền `results/reproduced_metrics.json` để tự động cập nhật toàn bộ các bảng dưới đây!

### 3.1. Kết quả Suy luận Số học & Hiệu ứng Quy mô Mô hình (Arithmetic & Scaling) — `[TV1]`

**Bảng 2: Đối chiếu độ chính xác (%) trên các tập Arithmetic Reasoning (Standard vs CoT vs CoT + Ext. Calc)**

| Benchmark | Bài báo gốc — PaLM 540B (Std / CoT / +Calc) | Bài báo gốc — GPT-3 175B (Std / CoT) | Nhóm — Small `[TBD]` (Std / CoT) | Nhóm — Medium `[TBD]` (Std / CoT) | Nhóm — Large `[TBD]` (Std / CoT / +Calc) | $\Delta_{\text{CoT}}$ Nhóm (Large) | $\Delta_{\text{gap}}$ CoT (vs PaLM 540B) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **GSM8K** | 17.9 / **56.9** / 58.6 | 15.6 / **46.9** | `[TBD]` / `[TBD]` | `[TBD]` / `[TBD]` | `[TBD]` / `[TBD]` / `[TBD]` | `[TBD]` | `[TBD]` |
| **SVAMP** | 69.4 / **79.0** / 79.8 | 65.7 / **68.9** | `[TBD]` / `[TBD]` | `[TBD]` / `[TBD]` | `[TBD]` / `[TBD]` / `[TBD]` | `[TBD]` | `[TBD]` |
| **MAWPS (MultiArith)** | 42.2 / **94.7** / — | 33.8 / **91.7** | `[TBD]` / `[TBD]` | `[TBD]` / `[TBD]` | `[TBD]` / `[TBD]` / — | `[TBD]` | `[TBD]` |

- *Hình 1 (TV1 vẽ từ notebook 01):* Đường cong Scaling (trục X: kích thước mô hình; trục Y: Solve rate %) so sánh Standard vs CoT của nhóm cạnh đường tham chiếu bài báo gốc.

### 3.2. Kết quả Suy luận Thường thức, Ablation Study & Độ bền Prompt — `[TV2]`

**Bảng 3: Đối chiếu độ chính xác (%) trên các tập Commonsense Reasoning**

| Benchmark | PaLM 540B (Std / CoT / $\Delta$) | GPT-3 175B (Std / CoT / $\Delta$) | Nhóm `[TBD-Model]` (Std / CoT / $\Delta$) | $\Delta_{\text{gap}}$ CoT (vs PaLM 540B) |
| :--- | :---: | :---: | :---: | :---: |
| **CSQA** | 78.1 / **79.9** (+1.8) | 79.5 / 73.5 (-6.0) | `[TBD]` / `[TBD]` (`[TBD]`) | `[TBD]` |
| **StrategyQA** | 68.6 / **77.8** (+9.2) | 65.9 / 65.4 (-0.5) | `[TBD]` / `[TBD]` (`[TBD]`) | `[TBD]` |
| **Sports Understanding** | 80.5 / **95.4** (+14.9) | 69.6 / **82.4** (+12.8) | `[TBD]` / `[TBD]` (`[TBD]`) | `[TBD]` |

**Bảng 4: Kết quả Ablation Study & Robustness trên GSM8K (đối chiếu Table 6 — LaMDA 137B)**

| Biến thể Prompt | Bài báo gốc — LaMDA 137B (%) | Nhóm — `[TBD-Model]` (%) | Nhận xét định lượng |
| :--- | :---: | :---: | :--- |
| Standard prompting (Baseline) | 6.5 ± 0.4 | `[TBD]` | Mốc cơ sở |
| **Chain-of-Thought (Annotator A)** | **14.3 ± 0.4** | **`[TBD]`** | Cải thiện mạnh nhất |
| *Ablation:* Equation only | 5.4 ± 0.2 | `[TBD]` | Thiếu bước diễn giải ngôn ngữ tự nhiên |
| *Ablation:* Variable compute only (`...`) | 6.4 ± 0.3 | `[TBD]` | Tăng token vô nghĩa không giúp suy luận |
| *Ablation:* Reasoning after answer | 6.1 ± 0.4 | `[TBD]` | Chuỗi suy luận phải sinh *trước* đáp án |
| *Robustness:* Annotator B (Table 29) | 15.5 ± 0.6 | `[TBD]` | Kiểm tra độc lập văn phong |
| *Robustness:* Annotator C (Table 30) | 17.6 ± 1.0 | `[TBD]` | Kiểm tra độc lập văn phong |

- *Hình 2 (TV2 vẽ từ notebook 02):* Biểu đồ cột Ablation 5 biến thể (tương ứng Fig. 5) + biểu đồ đường quét số shot $K \in \{1, 2, 4, 8\}$ (tương ứng Fig. 11).

### 3.3. Kết quả Suy luận Ký hiệu (In-domain vs OOD) & Phân tích Lỗi — `[TV3]`

**Bảng 5: Đối chiếu Khái quát hóa Độ dài (In-domain 2 bước vs OOD 3–4 bước — đối chiếu Table 5)**

| Tác vụ & Độ dài | PaLM 540B (Std / CoT) | LaMDA 137B (Std / CoT) | Nhóm `[TBD-Model]` (Std / CoT) | $\Delta_{\text{CoT}}$ Nhóm |
| :--- | :---: | :---: | :---: | :---: |
| **Last Letter — 2 từ (In-domain)** | 7.6 / **99.4** | 5.8 / **77.5** | `[TBD]` / `[TBD]` | `[TBD]` |
| **Last Letter — 4 từ (OOD)** | 0.0 / **63.0** | 0.0 / **13.5** | `[TBD]` / `[TBD]` | `[TBD]` |
| **Coin Flip — 2 lượt (In-domain)** | 98.1 / **100.0** | 49.0 / **99.6** | `[TBD]` / `[TBD]` | `[TBD]` |
| **Coin Flip — 4 lượt (OOD)** | 54.8 / **90.2** | 49.1 / **74.5** | `[TBD]` / `[TBD]` | `[TBD]` |

**Bảng 6: Phân tích Lỗi thủ công trên GSM8K (đối chiếu Appendix D.2 — 50 mẫu sai của LaMDA 137B)**

| Nhóm lỗi (Appendix D.2) | Bài báo gốc — LaMDA 137B (%) | Nhóm — `[TBD-Model]` (số mẫu / %) | Ví dụ ngắn |
| :--- | :---: | :---: | :--- |
| Calculator error only | 8% | `[TBD]` / `[TBD]%` | Sai phép nhân/cộng dù lập luận đúng |
| Symbol mapping error | 16% | `[TBD]` / `[TBD]%` | Ghép nhầm con số trong đề vào phép tính |
| One step missing | 22% | `[TBD]` / `[TBD]%` | Thiếu 1 bước cộng/trừ cuối cùng |
| Semantic understanding / Incoherent CoT | 54% | `[TBD]` / `[TBD]%` | Hiểu sai ngữ nghĩa đề bài hoặc lập luận mâu thuẫn |

---

## 5. Discussion & Conclusion (2.0 – 2.5 trang) — `[TV3 chủ trì + TV1 + TV2]`

### 4.1. Diễn giải sự khác biệt giữa Kết quả Tái lập và Bài báo Gốc (Trọng tâm chấm điểm!)
Nhóm phân tích có cấu trúc theo 5 nguyên nhân (ghi chép dữ liệu dẫn chứng tại `docs/experiment_log_and_gap.md`):
1. **Dịch chuyển ngưỡng nổi (*Emergent Ability Threshold*):** Bài báo gốc (2022) dùng các mô hình nền thế hệ cũ (LaMDA/GPT-3/PaLM) nên CoT chỉ bật mạnh ở ~100B tham số; các mô hình mở hiện đại (7B–14B) được huấn luyện trước trên lượng lớn dữ liệu code/toán và có *instruction-tuning / RLHF*, nên CoT có thể hoạt động tốt ở quy mô nhỏ hơn nhiều — hoặc ngược lại, Standard Prompting trên model instruct mới đã tự có xu hướng giải thích ngắn nên $\Delta_{\text{CoT}}$ có thể thu hẹp.
2. **Khác biệt năng lực tính toán số học nội tại & tác động của External Calculator:** So sánh tỷ lệ lỗi *Calculator error* của nhóm với 8% trong LaMDA 137B.
3. **Ảnh hưởng của kích thước tập con (Subset Sampling Variance):** Đánh giá sai số chuẩn $\text{SE} = \sqrt{\frac{p(1-p)}{N}}$ khi dùng $N=200$ so với full GSM8K ($N=1,319$).
4. **Độ nhạy với trích xuất đáp án & định dạng đầu ra:** Mô hình instruct mới đôi khi sinh Markdown/LaTeX (`\boxed{...}`), ảnh hưởng trực tiếp tới parser nếu không chuẩn hóa.
5. **Bản chất của CoT qua Ablation & Symbolic OOD:** Tổng hợp bằng chứng thực nghiệm của nhóm khẳng định hay phản bác kết luận của Wei et al. (2022).

### 4.2. Hạn chế thực nghiệm (Threats to Validity) & Hướng phát triển (0.5 trang)
- Chưa thử nghiệm Self-Consistency (Wang et al., 2022a) hay Zero-shot CoT (*"Let's think step by step"* — Kojima et al., 2022) do giới hạn phạm vi tái lập bài báo gốc.
- Nguy cơ rò rỉ dữ liệu (*benchmark contamination*) ở các mô hình mở phát hành sau 2022 đối với GSM8K/CSQA (liên hệ trực tiếp Section 4 của bài báo *Few-Shot Learners*!).

### 4.3. Kết luận (0.4 trang)
- Tóm tắt câu trả lời ngắn gọn cho RQ1–RQ4 và giá trị thực tiễn của việc tái lập CoT trong điều kiện tài nguyên sinh viên.

---

## 6. References (0.5 – 1.0 trang)
- Trích dẫn đầy đủ Brown et al. (2020), Wei et al. (2022), Cobbe et al. (2021), Patel et al. (2021), Koncel-Kedziorski et al. (2016), Talmor et al. (2019), Geva et al. (2021), BIG-bench (2021), Wang et al. (2022a), và các mô hình mở nhóm sử dụng.

---

## 7. Appendix (≤ 20 trang — khuyến nghị 5–10 trang) — `[TV3 tổng hợp]`
- **Appendix A:** Full Few-Shot Prompts sử dụng trong thực nghiệm (trích từ Tables 20–30).
- **Appendix B:** Chi tiết kỹ thuật bộ trích xuất đáp án (`extract_answer`) và External Calculator an toàn (AST-based `safe_eval_arithmetic`).
- **Appendix C:** Ví dụ định tính (Qualitative Examples) các chuỗi CoT đúng và các trường hợp sai tiêu biểu thuộc 4 nhóm lỗi của mô hình nhóm.
- **Appendix D:** Bảng kết quả mở rộng (quét $K$-shot, từng seed, thống kê thời gian suy luận & tài nguyên GPU/API).
