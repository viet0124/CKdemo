# GitHub · main, dev và bốn nhánh feature

Repo chung: https://github.com/viet0124/CKdemo. Dùng tài khoản GitHub của chính người thực hiện; một thành viên khác review PR. Các lệnh dưới đây dùng Windows CMD. ZIP được lưu ở Downloads; nếu tên file khác, thay bằng tên thực tế.

## 1. Trạng thái hiện tại và quy ước

- `main`: phiên bản cũ, giữ nguyên đến khi chốt dự án.
- `backup/old-structure`: sao lưu source cũ, không chỉnh sửa.
- `dev`: Base mới, 2 unit test đã PASS; nhánh tích hợp chung.
- `feature/arithmetic`, `feature/commonsense`, `feature/symbolic`: đã tạo từ Base, thành viên clone nhánh có sẵn; không tạo lại từ main.
- `feature/integration`: tạo sau khi ba PR thành viên đã merge vào dev.

Không chạy lại lệnh xóa Base, không đưa gói 05 lên thay cho phần việc của từng người. Người điều phối cấp quyền collaborator nếu cần. Chỉ commit những thay đổi thực tế của mình, ghi rõ phần AI hỗ trợ.

## 2. Mỗi thành viên nhận ZIP, clone nhánh và kiểm thử

| Người | Nhánh | ZIP | Unit test riêng | Nhóm file stage |
|---|---|---|---|---|
| TV1 | feature/arithmetic | 01_member_arithmetic.zip | tests.test_arithmetic tests.test_calculator tests.test_model_loader | src/arithmetic, src/core/model_loader.py, src/core/inference.py, prompts/gsm8k.json, configs/arithmetic.yaml, notebooks/01_arithmetic.ipynb, ba test TV1 |
| TV2 | feature/commonsense | 02_member_commonsense.zip | tests.test_commonsense tests.test_prompt_builder | src/commonsense, src/core/dataset_loader.py, src/core/prompt_builder.py, prompts/commonsenseqa.json, configs/commonsense.yaml, notebooks/02_commonsense.ipynb, hai test TV2 |
| TV3 | feature/symbolic | 03_member_symbolic.zip | tests.test_symbolic tests.test_checkpoint | src/symbolic, src/core/evaluator.py, src/core/checkpoint.py, src/core/logger.py, analysis/statistics.py, analysis/visualization.py, hai prompt Symbolic, configs/symbolic.yaml, notebooks/03_symbolic.ipynb, hai test TV3 |

Nếu đã clone repo, không cần clone lại: kiểm tra `git status` sạch, `git fetch origin`, rồi `git switch` sang feature có sẵn và `git pull --ff-only`. Nếu clone mới, chạy đúng khối lệnh tương ứng sau. Đảm bảo file ZIP riêng đã nằm trong Downloads.

### TV1 – Arithmetic

```bat
cd /d "%USERPROFILE%\Downloads"
git clone -b feature/arithmetic https://github.com/viet0124/CKdemo.git CKdemo-arithmetic
cd CKdemo-arithmetic
git merge origin/dev
python -m zipfile -e "%USERPROFILE%\Downloads\01_member_arithmetic.zip" .
python -m unittest tests.test_base tests.test_arithmetic tests.test_calculator tests.test_model_loader -v
code .
```

### TV2 – Commonsense

```bat
cd /d "%USERPROFILE%\Downloads"
git clone -b feature/commonsense https://github.com/viet0124/CKdemo.git CKdemo-commonsense
cd CKdemo-commonsense
git merge origin/dev
python -m zipfile -e "%USERPROFILE%\Downloads\02_member_commonsense.zip" .
python -m unittest tests.test_base tests.test_commonsense tests.test_prompt_builder -v
code .
```

### TV3 – Symbolic

```bat
cd /d "%USERPROFILE%\Downloads"
git clone -b feature/symbolic https://github.com/viet0124/CKdemo.git CKdemo-symbolic
cd CKdemo-symbolic
git merge origin/dev
python -m zipfile -e "%USERPROFILE%\Downloads\03_member_symbolic.zip" .
python -m unittest tests.test_base tests.test_symbolic tests.test_checkpoint -v
code .
```

Nếu `git merge` có conflict, dừng để xử lý trước khi tiếp tục. Nếu thiếu thư viện CPU, có thể dùng môi trường ảo và cài:

```bat
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install "PyYAML>=6,<7" "numpy>=1.24,<3" "matplotlib>=3.7,<4"
```

Chạy lại test tương ứng. Notebook riêng có chế độ CPU_CHECK để kiểm tra module; không cần tải model để phát triển. Nếu test thiếu module của người khác, ghi rõ phụ thuộc và kiểm thử lại trên bản tích hợp; không tuyên bố PASS khi chưa chạy. Không dùng FULL trên branch chỉ có một gói vì runner và các module chung chưa đủ.

Mỗi người đọc code, kiểm tra trường hợp biên, chỉnh sửa/hoàn thiện phần được giao, lưu kết quả test. Kiểm tra `git branch --show-current` và `git status --short` trước khi stage.

Ví dụ stage và commit TV1:

```bat
git add src/arithmetic src/core/inference.py src/core/model_loader.py prompts/gsm8k.json configs/arithmetic.yaml notebooks/01_arithmetic.ipynb tests/test_arithmetic.py tests/test_calculator.py tests/test_model_loader.py
git diff --cached --stat
git diff --cached
git commit -m "feat(arithmetic): implement and validate experiments"
git push -u origin feature/arithmetic
```

TV2 và TV3 dùng đường dẫn trong bảng sở hữu, ví dụ:

```bat
rem TV2 - chỉ chạy trên feature/commonsense
git add src/commonsense src/core/dataset_loader.py src/core/prompt_builder.py prompts/commonsenseqa.json configs/commonsense.yaml notebooks/02_commonsense.ipynb tests/test_commonsense.py tests/test_prompt_builder.py
git diff --cached --stat
git commit -m "feat(commonsense): implement and validate experiments"
git push -u origin feature/commonsense
```

```bat
rem TV3 - chỉ chạy trên feature/symbolic
git add src/symbolic src/core/evaluator.py src/core/checkpoint.py src/core/logger.py analysis/statistics.py analysis/visualization.py prompts/coin_flip.json prompts/last_letter.json configs/symbolic.yaml notebooks/03_symbolic.ipynb tests/test_checkpoint.py tests/test_symbolic.py
git diff --cached --stat
git commit -m "feat(symbolic): implement and validate experiments"
git push -u origin feature/symbolic
```

Các commit message là ví dụ, điều chỉnh theo thay đổi thật. Trên GitHub chọn Pull requests → New pull request, **base: dev**, compare: feature của mình. Ghi rõ thay đổi, test đã chạy, kết quả, AI hỗ trợ và việc còn chờ GPU. Nhờ người khác review. Dùng Create a merge commit nếu repo cho phép. Khi cần đồng bộ dev mới, trên feature đã sạch chạy `git fetch origin`, `git merge origin/dev`, xử lý conflict, kiểm thử và push.

## 3. Tích hợp sau ba PR

Người điều phối dùng clone C:\CKdemo-update đang có. Sau khi ba PR đã merge:

```bat
cd /d C:\CKdemo-update
git switch dev
git pull --ff-only origin dev
git switch -c feature/integration
python -m zipfile -e "%USERPROFILE%\Downloads\04_integration.zip" .
python -m pip install "PyYAML>=6,<7" "numpy>=1.24,<3" "matplotlib>=3.7,<4"
python -m unittest discover -s tests -v
git status --short
```

Gói 04 có README chính thức. Cập nhật README để PR vào dev, ưu tiên chạy notebook riêng trước; kiểm tra các hướng dẫn còn nhắc workflow main cũ. Không chép gói 05 cũ đè lên code thành viên. Nếu đã có feature/integration, switch sang nhánh đó và merge dev thay vì tạo lại. Sau khi test đạt:

```bat
git add README.md configs/full_experiment.yaml src/core/archive.py src/experiment_runner.py notebooks/04_run_all_experiments.ipynb analysis/compare_with_paper.py analysis/report.py analysis/merge_results.py tests/test_integration.py tests/test_merge.py docs/
git diff --cached --stat
git commit -m "feat(integration): validate member experiments and result merging"
git push -u origin feature/integration
```

Tạo PR base dev, compare feature/integration, review và merge. Sau đó:

```bat
git switch dev
git pull --ff-only origin dev
git rev-parse HEAD
git archive --format=zip --output="%USERPROFILE%\Downloads\05_full_repository_integrated.zip" HEAD
```

Ghi SHA và dùng đúng ZIP mới cho tất cả phiên Kaggle (đặt SOURCE rõ ràng nếu tên ZIP khác tên tự tìm mặc định). Không chạy từ bản 05 cũ khi đã có thay đổi code.

## 4. Chạy thực nghiệm: ưu tiên phần riêng trước

Cả ba dùng cùng bản source tích hợp, chọn notebook và config đúng vai trò, PILOT rồi FULL theo quota; xem hướng dẫn `docs/kaggle_guide.md` sau khi tích hợp. Lưu checkpoint và results.zip của mình. Gửi ba file kết quả cho điều phối. Từ gốc repo tích hợp, đặt ZIP kết quả cạnh nhau rồi chạy:

```bat
python -m analysis.merge_results ck-arithmetic-results.zip ck-commonsense-results.zip ck-symbolic-results.zip --out team_report
```

Notebook 04 chạy SMOKE_TEST để kiểm chứng tổng; FULL riêng sau các lượt thành viên nếu đủ quota. Dùng OUTPUT riêng, lưu ck-full-results.zip riêng. Không gộp kết quả full với ba ZIP thành viên như dữ liệu độc lập; so sánh hai lượt và ghi cấu hình, SHA, số mẫu thực tế. Nếu thiếu quota, giữ kết quả đã chạy thật và báo phần thiếu. Không commit weights, cache, credentials; chọn kết quả và minh chứng phù hợp để đưa lên GitHub.

## 5. Chốt phiên bản chính thức

Sau khi hoàn tất kiểm thử, review báo cáo và lưu kết quả, tạo PR `base: main`, `compare: dev`. Review toàn bộ thay đổi và merge; giữ backup/old-structure. Không force push. Xem [bảng sở hữu](file_ownership.md) và [phân công](work_division_3_members.md).
