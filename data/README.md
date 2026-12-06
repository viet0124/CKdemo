# Hướng dẫn Tập dữ liệu (Datasets)

Toàn bộ danh mục dữ liệu bám sát **Appendix E.3** của bài báo *Chain-of-Thought Prompting Elicits Reasoning in Large Language Models* (Wei et al., 2022). Không commit file dữ liệu dung lượng lớn vào GitHub (`data/raw/` đã có trong `.gitignore`); thay vào đó nhóm lưu script/hướng dẫn tải và các tập subset cố định `seed=42` để đảm bảo tái lập.

## 1. Arithmetic Reasoning (Phụ trách: TV1)
| Benchmark | Kích thước gốc ($N$) | Nguồn chính thức / HuggingFace | Ghi chú tái lập |
| :--- | :---: | :--- | :--- |
| **GSM8K** | 1,319 (test) | `openai/gsm8k` (`main`) — [GitHub](https://github.com/openai/grade-school-math) | Chọn subset cố định `seed=42` (vd 200 mẫu) hoặc chạy full nếu đủ quota. |
| **SVAMP** | 1,000 | `ChilleD/SVAMP` — [GitHub](https://github.com/arkilpatel/SVAMP) | Biến thể cấu trúc bài toán tiểu học. |
| **MAWPS (MultiArith)** | 600 | `ChilleD/MultiArith` (từ MAWPS, Koncel-Kedziorski et al., 2016) | Tập con khó nhất của MAWPS (đa bước). |
| **ASDiv** *(tùy chọn)* | 2,096 | [GitHub](https://github.com/chaochun/nlu-asdiv-dataset) | Bổ sung nếu dư tài nguyên. |
| **AQuA** *(tùy chọn)* | 254 | `deepmind/aqua_rat` — [GitHub](https://github.com/deepmind/AQuA) | Trắc nghiệm 5 lựa chọn (4-shot Table 21). |

## 2. Commonsense Reasoning (Phụ trách: TV2)
| Benchmark | Nguồn chính thức / HuggingFace | Số shot gốc |
| :--- | :--- | :---: |
| **CSQA** | `tau/commonsense_qa` (validation split) | 7-shot (Table 24) |
| **StrategyQA** | BIG-Bench `strategyqa` / `ChilleD/StrategyQA` | 6-shot (Table 25) |
| **Date Understanding** *(tùy chọn)* | BIG-Bench `date_understanding` | 6-shot (Table 26) |
| **Sports Understanding** | BIG-Bench `sports_understanding` | 8-shot (Table 27) |

## 3. Symbolic Reasoning — Tổng hợp tự động (Phụ trách: TV3)
Không cần tải ngoài; sinh trực tiếp bằng `src/symbolic_data.py` với `seed=42` theo đúng mô tả Section 5 của bài báo:
- **Last Letter Concatenation:** In-domain (`num_words=2`), OOD (`num_words=3`, `num_words=4`).
- **Coin Flip (State Tracking):** In-domain (`num_flips=2`), OOD (`num_flips=3`, `num_flips=4`).
