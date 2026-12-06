# Tái lập Thực nghiệm: Chain-of-Thought Prompting Elicits Reasoning in Large Language Models

> **Đồ án cuối kỳ — Các Hệ thống Thông minh (HTTM)**  
> - **Bài báo cơ sở (Baseline):** *Language Models are Few-Shot Learners* (Brown et al., NeurIPS 2020)  
> - **Bài báo nâng cao (Tái lập):** *Chain-of-Thought Prompting Elicits Reasoning in Large Language Models* (Wei et al., NeurIPS 2022, arXiv:2201.11903v6)

## 1. Thành viên nhóm & Phân công
Chi tiết tại [docs/work_division_3_members.md](docs/work_division_3_members.md) và quy chuẩn Git/Branch/PR tại [docs/git_workflow.md](docs/git_workflow.md).

| STT | Họ và tên | MSSV | Phụ trách chính |
| :---: | :--- | :--- | :--- |
| 1 | [TV1 — Điền tên] | [MSSV] | Arithmetic Reasoning (GSM8K, SVAMP, MultiArith) & Core Pipeline |
| 2 | [TV2 — Điền tên] | [MSSV] | Commonsense Reasoning (CSQA, StrategyQA, Sports) & Ablation/Robustness |
| 3 | [TV3 — Điền tên] | [MSSV] | Symbolic Reasoning (In-domain/OOD), Error Analysis & Comparison Synthesis |

## 2. Cấu trúc thư mục
```text
CKdemo/
├── README.md                              # Hướng dẫn cài đặt, chạy thực nghiệm & phân công
├── requirements.txt                       # Thư viện Python cần thiết
├── configs/
│   ├── original_paper.yaml                # Thiết lập gốc của Wei et al. (2022)
│   └── reproduced_setting.yaml            # Thiết lập tái lập của nhóm (mô hình, subset, phần cứng)
├── data/
│   └── README.md                          # Nguồn tải dataset & quy ước lấy mẫu (seed=42)
├── src/
│   ├── utils.py                           # Cố định seed, đọc/ghi YAML & JSON
│   ├── prompts.py                         # Toàn bộ prompt gốc (Tables 20–30) + biến thể Ablation
│   ├── llm_client.py                      # Giao diện gọi LLM (Mock offline / OpenAI-compatible API / Ollama)
│   ├── symbolic_data.py                   # Bộ sinh dữ liệu Last Letter Concat & Coin Flip (In-domain/OOD)
│   └── evaluator.py                       # Trích xuất đáp án, External Calculator an toàn & tính Accuracy
├── notebooks/
│   ├── 01_tv1_arithmetic_reasoning.ipynb  # Thực nghiệm TV1: Arithmetic + Scaling + Ext. Calc
│   ├── 02_tv2_commonsense_and_ablation.ipynb # Thực nghiệm TV2: Commonsense + Ablation + Robustness
│   └── 03_tv3_symbolic_ood_and_error_analysis.ipynb # Thực nghiệm TV3: Symbolic OOD + Error Analysis
├── scripts/
│   └── generate_comparison_table.py       # Tự động xuất bảng đối chiếu gốc vs tái lập (Markdown & CSV)
├── results/
│   ├── original_paper_metrics.json        # Số liệu gốc trích từ Tables 1–7 của Wei et al. (2022)
│   ├── reproduced_metrics.json            # Kết quả thực nghiệm của nhóm (điền/ghi tự động từ notebook)
│   └── tables/                            # Bảng đối chiếu tự động sinh ra
├── docs/
│   ├── imrad_report_skeleton.md           # Dàn khung báo cáo IMRaD 12–15 trang + Appendix + bảng đối chiếu
│   ├── experiment_log_and_gap.md          # Nhật ký thực nghiệm & phân tích nguyên nhân chênh lệch
│   └── work_division_3_members.md         # Phân công chi tiết 3 thành viên & quy ước Git
├── tests/                                 # Unit tests kiểm tra pipeline offline
└── submission_XX/                         # Mẫu thư mục nộp bài (đổi XX thành STT nhóm 2 chữ số)
```

## 3. Cài đặt nhanh
```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux / macOS:
# source .venv/bin/activate

pip install -r requirements.txt
```

## 4. Kiểm tra pipeline offline (không cần API key / GPU)
```bash
pytest -v
python scripts/generate_comparison_table.py
```
Kết quả bảng đối chiếu mẫu sẽ được sinh tại `results/tables/comparison_summary.md` và `results/tables/comparison_summary.csv`.

## 5. Hướng dẫn chạy thực nghiệm thật
1. Cập nhật thông tin mô hình & API/Ollama trong `configs/reproduced_setting.yaml` (và đặt biến môi trường `OPENAI_API_KEY` nếu dùng API tương thích OpenAI như Groq / OpenRouter / Gemini / OpenAI).
2. Từng thành viên mở notebook tương ứng trong `notebooks/` (chạy được trên Local hoặc Google Colab/Kaggle), đổi `USE_MOCK = False` và chạy thực nghiệm.
3. Lưu kết quả JSON vào `results/reproduced_metrics.json` rồi chạy:
   ```bash
   python scripts/generate_comparison_table.py
   ```
4. Sử dụng bảng trong `results/tables/comparison_summary.md` và dàn khung tại `docs/imrad_report_skeleton.md` để hoàn thiện báo cáo trên Microsoft Word Template của giảng viên.
