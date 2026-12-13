# Tái lập thực nghiệm: Chain-of-Thought Prompting Elicits Reasoning in Large Language Models

## Thông tin đồ án cuối kỳ

- **Tên học phần:** Các Hệ thống Thông minh
- **Lớp học phần:** `22nh10`
- **Nhóm thực hiện:** `Nhóm 09`
- **Giảng viên hướng dẫn:** TS. Ninh Khánh Duy
- **Đề tài (Bài báo nâng cao):** *Chain-of-Thought Prompting Elicits Reasoning in Large Language Models* — Jason Wei, Xuezhi Wang, Dale Schuurmans, Maarten Bosma, Brian Ichter, Fei Xia, Ed Chi, Quoc Le, Denny Zhou (NeurIPS 2022, [arXiv:2201.11903](https://arxiv.org/abs/2201.11903))
- **Bài báo cơ sở (Baseline):** *Language Models are Few-Shot Learners* — Tom B. Brown et al. (NeurIPS 2020, [arXiv:2005.14165](https://arxiv.org/abs/2005.14165))

### Danh sách thành viên nhóm & GitHub ID

| Vai trò | Họ và tên | MSSV | GitHub ID | Phụ trách chính & Nhánh đóng góp |
| :--- | :--- | :---: | :--- | :--- |
| **TV1** | Cao Đình Thành | `[Điền MSSV]` | [`@thanhk22`](https://github.com/thanhk22) | **Arithmetic (GSM8K & External Calculator)**, Model Loader & Inference (`feature/arithmetic`, `result/arithmetic`) |
| **TV2** | Nguyễn Quốc Việt | `102220217` | [`@viet0124`](https://github.com/viet0124) | **Commonsense (CommonsenseQA)**, Dataset Loader, Prompt Builder, Quản lý repo & Demo UI (`feature/commonsense`, `result/commonsense`, `feature/demo-ui`) |
| **TV3** | `Trần Bi Tôn` | `[Điền MSSV]` | [`@tranbiton1803`](https://github.com/tranbiton1803) | **Symbolic (Coin Flip, Last Letter)**, Evaluator, Checkpoint, Thống kê & Tích hợp pipeline (`feature/symbolic`, `feature/integration`, `result/symbolic`) |

---

## 1. Mục tiêu & Thiết lập thực nghiệm

Do các mô hình gốc trong bài báo (PaLM 540B, LaMDA 137B, GPT-3 `text-davinci-002`) không công khai hoặc đã ngừng cung cấp, nhóm tái lập phương pháp **few-shot Standard Prompting vs. few-shot Chain-of-Thought (CoT) Prompting** trên họ mô hình mở **Qwen2.5 Base** (không dùng bản Instruct để tránh nhiễu instruction-tuning vào baseline Standard):

- **Mô hình & lượng tử hóa:** `Qwen/Qwen2.5-{0.5B, 1.5B, 3B, 7B, 14B}` (ghim revision trong [`configs/base.yaml`](configs/base.yaml)), 4-bit NF4 (`double_quant=true`, `float16`), giải mã greedy (`do_sample=False`, `num_beams=1`), `seed=42`.
- **Phần cứng & môi trường đồng nhất:** Kaggle Tesla T4 × 2 (`Python 3.13.16`, `torch 2.11.0+cu130`, `transformers 4.57.1`, `bitsandbytes 0.48.2`).
- **Tổng quy mô hoàn thành:** **6.000 / 6.000 lượt suy luận chính thức** (28/28 cấu hình đạt `complete = True`, `0` lỗi kỹ thuật, xác thực toàn vẹn SHA-256 & `manifest.json`).

---

## 2. Tóm tắt kết quả thực nghiệm (`team_report/`)

| Benchmark | Số mẫu / phương pháp | Quy mô mô hình | Standard (%) | CoT (%) | Δ CoT (pp) | McNemar *p* | Ghi chú chính |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **GSM8K** | 300 | `0.5B` | 4.7 | **28.3** | +23.7 | `< 1e-4` | External Calculator: `31.0%` (+2.7 pp) |
| **GSM8K** | 300 | `1.5B` | 8.3 | **57.7** | +49.3 | `< 1e-4` | External Calculator: `59.7%` (+2.0 pp) |
| **GSM8K** | 300 | `3B` | 12.3 | **65.7** | +53.3 | `< 1e-4` | External Calculator: `67.0%` (+1.3 pp) |
| **GSM8K** | 300 | `7B` | 24.3 | **80.0** | +55.7 | `< 1e-4` | External Calculator: `81.3%` (+1.3 pp) |
| **GSM8K** | 300 | `14B` | 34.0 | **84.3** | +50.3 | `< 1e-4` | External Calculator: `84.3%` (+0.0 pp) |
| **CommonsenseQA** | 200 | `0.5B` | 45.5 | 46.0 | +0.5 | `1.0000` | Không có ý nghĩa thống kê (`p ≥ 0.05`) |
| **CommonsenseQA** | 200 | `3B` | 76.5 | 73.5 | -3.0 | `0.3915` | Không có ý nghĩa thống kê (`p ≥ 0.05`) |
| **CommonsenseQA** | 200 | `14B` | 83.5 | 78.5 | -5.0 | `0.0872` | Khớp tinh thần bài gốc (GPT-3 175B Table 4: 79.5→73.5%) |
| **Coin Flip** *(2/3/4 bước)* | 150 | `0.5B` / `3B` / `14B` | 54.0 / 53.3 / 66.0 | **66.7** / **95.3** / **100.0** | +12.7 / +42.0 / +34.0 | `0.0448` / `< 1e-4` / `< 1e-4` | `14B CoT` đạt **100.0%** trên OOD-4 (0.0 pp drop) |
| **Last Letter** *(2/3/4 từ)* | 150 | `0.5B` / `3B` / `14B` | 0.7 / 3.3 / 5.3 | 1.3 / **45.3** / **66.7** | +0.7 / +42.0 / +61.3 | `1.0000` / `< 1e-4` / `< 1e-4` | OOD-4 `14B`: Standard `0.0%` → CoT `38.0%` |

Chi tiết toàn bộ bảng thống kê, khoảng tin cậy 95%, kiểm định McNemar, phân tích lỗi và biểu đồ nằm tại [`team_report/report/`](team_report/report/).

---

## 3. Cấu trúc repository

```text
CKdemo/
├── src/
│   ├── core/                    # Interface, config, model loader, inference, prompt builder, evaluator, checkpoint
│   ├── arithmetic/              # GSM8K extractor & External Calculator (TV1)
│   ├── commonsense/             # CommonsenseQA extractor (TV2)
│   ├── symbolic/                # Last Letter & Coin Flip generators/extractors (TV3)
│   └── experiment_runner.py     # Pipeline điều phối SMOKE / PILOT / FULL / RESUME / REPORT_ONLY
├── configs/                     # Cấu hình YAML cố định seed, revision, token limits (base, arithmetic, commonsense, symbolic, full_experiment)
├── prompts/                     # Bộ exemplar gốc (GSM8K 8-shot, CSQA 7-shot, Coin Flip 8-shot, Last Letter 4-shot)
├── notebooks/                   # Notebook chạy Kaggle từng thành viên (01–03) và chạy tổng (04)
├── analysis/                    # Gộp kết quả (merge_results.py), thống kê, biểu đồ, đối chiếu bài báo gốc
├── result/                      # Kết quả & notebook đã chạy GPU của 3 thành viên (arithmetic, commonsense, symbolic)
├── team_report/                 # Báo cáo gộp chính thức (6.000/6.000 mẫu, đủ bảng CSV, JSONL, calculator, figures)
├── demo/                        # Ứng dụng Streamlit Demo bảo vệ (100% Offline Replay + Live Q&A Qwen2.5 Base)
├── tests/                       # Bộ 51 unit tests cho core, các benchmark, calculator và merge pipeline
├── docs/                        # Quy trình Git, phân quyền file, thiết kế thực nghiệm, hướng dẫn Kaggle
└── requirements.txt             # Phiên bản thư viện cố định cho thực nghiệm
```

---

## 4. Hướng dẫn cài đặt & sử dụng

### 4.1. Cài đặt môi trường Python

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux / macOS:
source .venv/bin/activate

pip install -r requirements.txt
pip install -r demo/requirements-demo.txt
```

### 4.2. Chạy kiểm thử đơn vị (CPU)

```bash
# 51 unit tests của toàn bộ pipeline nghiên cứu
python -m unittest discover -s tests -v

# 7 unit tests + kiểm tra không còn dữ liệu MOCK cho Demo UI
python -m unittest demo/test_demo.py -v
python demo/test_demo.py --check-submission
```

### 4.3. Chạy lại thực nghiệm trên Kaggle GPU

Xem hướng dẫn chi tiết từng bước (cài đặt Kaggle T4 × 2, `PILOT → FULL → RESUME`, tải `*-results.zip` và gộp bằng `python -m analysis.merge_results`) tại [`docs/kaggle_guide.md`](docs/kaggle_guide.md).

### 4.4. Chạy Demo UI phục vụ bảo vệ (1 lệnh)

Demo mặc định nạp dữ liệu thật từ `team_report/report/` và `demo/data/` (**100% Offline Replay** cho Tab 01–02; Tab 03 hỗ trợ **Live Q&A** với đúng trọng số `Qwen2.5 Base` từ cache offline):

- **Windows:**
  ```bat
  demo\run_demo.bat
  ```
- **Linux / macOS:**
  ```bash
  bash demo/run_demo.sh
  ```
- Hoặc chạy trực tiếp:
  ```bash
  streamlit run demo/app.py --server.port 8501
  ```

---

## 5. Tài liệu tham khảo nội bộ

- [Thiết kế thực nghiệm & ma trận benchmark](docs/experiment_design.md)
- [Hướng dẫn chạy Kaggle & gộp kết quả](docs/kaggle_guide.md)
- [Phân công 3 thành viên & minh chứng đóng góp](docs/work_division_3_members.md)
- [Bảng quyền phụ trách từng file](docs/file_ownership.md)
- [Quy trình GitHub Workflow](docs/git_workflow.md)
