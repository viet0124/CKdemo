# Quyền phụ trách từng file

Mỗi đường dẫn tính từ gốc repository và nằm trong đúng một gói thành phần. Người được ghi ở cột phụ trách chịu trách nhiệm kiểm tra và duyệt thay đổi. Bảng mô tả phân công dự kiến; lịch sử PR, diff và log kiểm thử là căn cứ ghi nhận đóng góp thực tế.

| Đường dẫn trong repo | Gói | Phụ trách | Nhánh phát triển | Reviewer đề xuất |
|---|---|---|---|---|
| `.gitignore` | 00 | Điều phối (hợp đồng chung) | `dev` | Đại diện ba module |
| `analysis/__init__.py` | 00 | Điều phối (hợp đồng chung) | `dev` | Đại diện ba module |
| `configs/base.yaml` | 00 | Điều phối (hợp đồng chung) | `dev` | Đại diện ba module |
| `docs/file_ownership.md` | 00 | Điều phối (hợp đồng chung) | `dev` | Đại diện ba module |
| `docs/git_workflow.md` | 00 | Điều phối (hợp đồng chung) | `dev` | Đại diện ba module |
| `docs/work_division_3_members.md` | 00 | Điều phối (hợp đồng chung) | `dev` | Đại diện ba module |
| `requirements.txt` | 00 | Điều phối (hợp đồng chung) | `dev` | Đại diện ba module |
| `src/__init__.py` | 00 | Điều phối (hợp đồng chung) | `dev` | Đại diện ba module |
| `src/core/__init__.py` | 00 | Điều phối (hợp đồng chung) | `dev` | Đại diện ba module |
| `src/core/config.py` | 00 | Điều phối (hợp đồng chung) | `dev` | Đại diện ba module |
| `src/core/interfaces.py` | 00 | Điều phối (hợp đồng chung) | `dev` | Đại diện ba module |
| `tests/__init__.py` | 00 | Điều phối (hợp đồng chung) | `dev` | Đại diện ba module |
| `tests/test_base.py` | 00 | Điều phối (hợp đồng chung) | `dev` | Đại diện ba module |
| `configs/arithmetic.yaml` | 01 | TV1 | `feature/arithmetic` | TV2 hoặc điều phối |
| `notebooks/01_arithmetic.ipynb` | 01 | TV1 | `feature/arithmetic` | TV2 hoặc điều phối |
| `prompts/gsm8k.json` | 01 | TV1 | `feature/arithmetic` | TV2 hoặc điều phối |
| `src/arithmetic/__init__.py` | 01 | TV1 | `feature/arithmetic` | TV2 hoặc điều phối |
| `src/arithmetic/calculator.py` | 01 | TV1 | `feature/arithmetic` | TV2 hoặc điều phối |
| `src/arithmetic/gsm8k.py` | 01 | TV1 | `feature/arithmetic` | TV2 hoặc điều phối |
| `src/core/inference.py` | 01 | TV1 | `feature/arithmetic` | TV2 hoặc điều phối |
| `src/core/model_loader.py` | 01 | TV1 | `feature/arithmetic` | TV2 hoặc điều phối |
| `tests/test_arithmetic.py` | 01 | TV1 | `feature/arithmetic` | TV2 hoặc điều phối |
| `tests/test_calculator.py` | 01 | TV1 | `feature/arithmetic` | TV2 hoặc điều phối |
| `tests/test_model_loader.py` | 01 | TV1 | `feature/arithmetic` | TV2 hoặc điều phối |
| `configs/commonsense.yaml` | 02 | TV2 | `feature/commonsense` | TV1 hoặc điều phối |
| `notebooks/02_commonsense.ipynb` | 02 | TV2 | `feature/commonsense` | TV1 hoặc điều phối |
| `prompts/commonsenseqa.json` | 02 | TV2 | `feature/commonsense` | TV1 hoặc điều phối |
| `src/commonsense/__init__.py` | 02 | TV2 | `feature/commonsense` | TV1 hoặc điều phối |
| `src/commonsense/commonsenseqa.py` | 02 | TV2 | `feature/commonsense` | TV1 hoặc điều phối |
| `src/core/dataset_loader.py` | 02 | TV2 | `feature/commonsense` | TV1 hoặc điều phối |
| `src/core/prompt_builder.py` | 02 | TV2 | `feature/commonsense` | TV1 hoặc điều phối |
| `tests/test_commonsense.py` | 02 | TV2 | `feature/commonsense` | TV1 hoặc điều phối |
| `tests/test_prompt_builder.py` | 02 | TV2 | `feature/commonsense` | TV1 hoặc điều phối |
| `analysis/statistics.py` | 03 | TV3 | `feature/symbolic` | TV1 hoặc điều phối |
| `analysis/visualization.py` | 03 | TV3 | `feature/symbolic` | TV1 hoặc điều phối |
| `configs/symbolic.yaml` | 03 | TV3 | `feature/symbolic` | TV1 hoặc điều phối |
| `notebooks/03_symbolic.ipynb` | 03 | TV3 | `feature/symbolic` | TV1 hoặc điều phối |
| `prompts/coin_flip.json` | 03 | TV3 | `feature/symbolic` | TV1 hoặc điều phối |
| `prompts/last_letter.json` | 03 | TV3 | `feature/symbolic` | TV1 hoặc điều phối |
| `src/core/checkpoint.py` | 03 | TV3 | `feature/symbolic` | TV1 hoặc điều phối |
| `src/core/evaluator.py` | 03 | TV3 | `feature/symbolic` | TV1 hoặc điều phối |
| `src/core/logger.py` | 03 | TV3 | `feature/symbolic` | TV1 hoặc điều phối |
| `src/symbolic/__init__.py` | 03 | TV3 | `feature/symbolic` | TV1 hoặc điều phối |
| `src/symbolic/names.py` | 03 | TV3 | `feature/symbolic` | TV1 hoặc điều phối |
| `src/symbolic/tasks.py` | 03 | TV3 | `feature/symbolic` | TV1 hoặc điều phối |
| `tests/test_checkpoint.py` | 03 | TV3 | `feature/symbolic` | TV1 hoặc điều phối |
| `tests/test_symbolic.py` | 03 | TV3 | `feature/symbolic` | TV1 hoặc điều phối |
| `README.md` | 04 | Điều phối (tích hợp) | `feature/integration` | Ba thành viên theo phần bị tác động |
| `analysis/compare_with_paper.py` | 04 | Điều phối (tích hợp) | `feature/integration` | Ba thành viên theo phần bị tác động |
| `analysis/merge_results.py` | 04 | Điều phối (tích hợp) | `feature/integration` | Ba thành viên theo phần bị tác động |
| `analysis/report.py` | 04 | Điều phối (tích hợp) | `feature/integration` | Ba thành viên theo phần bị tác động |
| `configs/full_experiment.yaml` | 04 | Điều phối (tích hợp) | `feature/integration` | Ba thành viên theo phần bị tác động |
| `docs/experiment_design.md` | 04 | Điều phối (tích hợp) | `feature/integration` | Ba thành viên theo phần bị tác động |
| `docs/kaggle_guide.md` | 04 | Điều phối (tích hợp) | `feature/integration` | Ba thành viên theo phần bị tác động |
| `docs/paper_comparison.md` | 04 | Điều phối (tích hợp) | `feature/integration` | Ba thành viên theo phần bị tác động |
| `docs/repository_audit.md` | 04 | Điều phối (tích hợp) | `feature/integration` | Ba thành viên theo phần bị tác động |
| `docs/update_notes.md` | 04 | Điều phối (tích hợp) | `feature/integration` | Ba thành viên theo phần bị tác động |
| `notebooks/04_run_all_experiments.ipynb` | 04 | Điều phối (tích hợp) | `feature/integration` | Ba thành viên theo phần bị tác động |
| `src/core/archive.py` | 04 | Điều phối (tích hợp) | `feature/integration` | Ba thành viên theo phần bị tác động |
| `src/experiment_runner.py` | 04 | Điều phối (tích hợp) | `feature/integration` | Ba thành viên theo phần bị tác động |
| `tests/test_integration.py` | 04 | Điều phối (tích hợp) | `feature/integration` | Ba thành viên theo phần bị tác động |
| `tests/test_merge.py` | 04 | Điều phối (tích hợp) | `feature/integration` | Ba thành viên theo phần bị tác động |

Gói 05 chứa toàn bộ các file trên. Mọi PR feature hướng vào `dev`; chỉ PR phát hành cuối cùng hướng từ `dev` vào `main`. Khi chạy GPU, xuất source từ commit `dev` đã tích hợp và kiểm thử, không dùng gói 05 cũ nếu code đã thay đổi. Điều phối có thể là một trong ba thành viên. Khi có thay đổi về phạm vi, cập nhật bảng này qua PR và ghi ngày thay đổi trong mô tả PR.
