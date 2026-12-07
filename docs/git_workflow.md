# GitHub · main và bốn nhánh feature

Dùng một repo chung. Trước khi chia việc, cả nhóm thống nhất URL, phiên bản source, tên ba người và người kiêm tích hợp. Dùng tài khoản Git của chính người làm việc và nhờ một thành viên khác review PR. Thư mục nộp cho giảng viên được mô tả trong README.

## 1. Người điều phối đưa base lên main

Các lệnh minh họa giả sử repo đã có `main`, các ZIP nằm ở thư mục cha của clone. Thay `URL_REPO` bằng URL chung. Nếu repo đang dùng có nội dung, giải nén vào thư mục tạm, so sánh với bản đang theo dõi, rồi đưa vào qua PR; giữ lịch sử hiện có. Nếu đã tích hợp gói 05 trước đây, làm việc dựa trên diff của bản cập nhật; mỗi người chỉ commit phần việc đã xác minh. Giữ nhánh cũ nếu nhóm cần tra lịch sử.

```sh
git clone URL_REPO ck-httm
cd ck-httm
git switch main
git pull --ff-only origin main
python -m zipfile -e ../00_base_project.zip .
python -m unittest tests.test_base -v
git status --short
git add .gitignore requirements.txt configs/base.yaml src/core src/__init__.py tests/test_base.py tests/__init__.py analysis/__init__.py docs/
git diff --cached --stat
git commit -m "chore: establish shared experiment contracts"
git push origin main
```

Nếu main được bảo vệ, tạo `feature/integration` để nộp base qua PR, sau đó tiếp tục tích hợp từ main mới. Commits dưới đây là ví dụ; chỉ commit sau khi có thay đổi thật.

## 2. Mỗi thành viên clone, chọn nhánh và giải nén gói của mình

| Người | Nhánh | ZIP | Unit test riêng | Nhóm file stage |
|---|---|---|---|---|
| TV1 | feature/arithmetic | 01_member_arithmetic.zip | tests.test_arithmetic tests.test_calculator tests.test_model_loader | src/arithmetic, src/core/model_loader.py, src/core/inference.py, prompts/gsm8k.json, configs/arithmetic.yaml, notebooks/01_arithmetic.ipynb, ba test TV1 |
| TV2 | feature/commonsense | 02_member_commonsense.zip | tests.test_commonsense tests.test_prompt_builder | src/commonsense, src/core/dataset_loader.py, src/core/prompt_builder.py, prompts/commonsenseqa.json, configs/commonsense.yaml, notebooks/02_commonsense.ipynb, hai test TV2 |
| TV3 | feature/symbolic | 03_member_symbolic.zip | tests.test_symbolic tests.test_checkpoint | src/symbolic, src/core/evaluator.py, src/core/checkpoint.py, src/core/logger.py, analysis/statistics.py, analysis/visualization.py, hai prompt Symbolic, configs/symbolic.yaml, notebooks/03_symbolic.ipynb, hai test TV3 |

Ví dụ trên clone của TV1:

```sh
git clone URL_REPO ck-member
cd ck-member
git switch main
git pull --ff-only origin main
git switch -c feature/arithmetic
python -m zipfile -e ../01_member_arithmetic.zip .
python -m unittest tests.test_base tests.test_arithmetic tests.test_calculator tests.test_model_loader -v
git status --short
```

TV2 và TV3 thay nhánh, ZIP và danh sách test bằng đúng dòng trong bảng. Mở notebook cá nhân ở `CPU_CHECK`, kiểm tra một trường hợp biên, rồi sửa hoặc hoàn thiện phần đã xác minh. Chạy lại test. Sau đó stage những đường dẫn thực sự thay đổi. Ví dụ cho TV1:

```sh
git add src/arithmetic src/core/inference.py src/core/model_loader.py prompts/gsm8k.json configs/arithmetic.yaml notebooks/01_arithmetic.ipynb tests/test_arithmetic.py tests/test_calculator.py tests/test_model_loader.py
git diff --cached
git commit -m "feat(arithmetic): verify chained calculator corrections"
git push -u origin feature/arithmetic
```

Mở GitHub → Pull requests → New pull request. Chọn **base main**, compare là **feature của mình**. Ghi vấn đề, file, ví dụ đã kiểm tra, lệnh và kết quả test, phần AI hỗ trợ, phần chờ GPU. Nhờ một thành viên khác review. Khi đạt, dùng **Create a merge commit** nếu repo cho phép. TV2/TV3 push vào nhánh tương ứng. Để lấy sửa đổi mới từ main khi PR còn mở, dùng `git fetch origin` rồi `git merge origin/main` trên feature; giải quyết conflict, kiểm thử, stage và push.

## 3. Người phụ trách tích hợp

Sau ba PR, cập nhật main, mở nhánh tích hợp rồi giải nén gói 04. Nếu nhánh đã có từ bước base, dùng `git switch feature/integration` và `git merge main`.

```sh
git switch main
git pull --ff-only origin main
git switch -c feature/integration
python -m zipfile -e ../04_integration.zip .
python -m pip install "PyYAML>=6,<7" "numpy>=1.24,<3" "matplotlib>=3.7,<4"
python -m unittest discover -s tests -v
git status --short
git add README.md configs/full_experiment.yaml src/core/archive.py src/experiment_runner.py notebooks/04_run_all_experiments.ipynb analysis/compare_with_paper.py analysis/report.py analysis/merge_results.py tests/test_integration.py tests/test_merge.py docs/
git diff --cached --stat
git commit -m "feat(integration): validate and combine member result exports"
git push -u origin feature/integration
```

Mở PR tích hợp vào main. Sau review, cả ba người dùng cùng commit tích hợp hoặc cùng gói 05 cho GPU. Dùng `git rev-parse HEAD` để ghi commit vào biên bản chạy. Bảng sở hữu từng đường dẫn nằm trong [file_ownership.md](file_ownership.md). Lưu dữ liệu thực nghiệm được chọn cho báo cáo theo hướng dẫn môn học; model weights, cache và credentials nằm ngoài Git.
