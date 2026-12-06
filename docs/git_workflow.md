# Luồng làm việc với Git & GitHub (Nhóm 3 thành viên)

> **Tại sao cần tuân thủ luồng này?**  
> Giảng viên chấm điểm một phần dựa trên **lịch sử commit trên GitHub** để đánh giá tiến trình và đóng góp thực sự của từng thành viên. Làm đúng luồng giúp: (1) không bị mất code hay đè file của nhau, (2) lịch sử commit thể hiện rõ công việc của cả **TV1, TV2, TV3**.

---

## 1. Thiết lập ban đầu (Làm 1 lần duy nhất)

1. **Nhóm trưởng** tạo repo mới trên GitHub (Private hoặc Public theo yêu cầu môn), đẩy bộ khung `CKdemo/` lên nhánh `main`:
   ```bash
   git init
   git branch -M main
   git add .
   git commit -m "chore: initialize CoT reproduction project skeleton"
   git remote add origin https://github.com/<username>/<repo-name>.git
   git push -u origin main
   ```
2. Vào **Settings → Collaborators** trên GitHub để mời:
   - 2 thành viên còn lại trong nhóm.
   - Giảng viên qua email **`ninhkhanhduy@gmail.com`** (**bắt buộc trước thời điểm nộp bài 20h ngày 13/12**).
3. Mỗi thành viên kiểm tra tên & email Git trên máy cá nhân khớp với tài khoản GitHub (để GitHub hiển thị đúng tác giả commit):
   ```bash
   git config user.name "Ho Ten Cua Ban"
   git config user.email "email-github-cua-ban@example.com"
   ```

---

## 2. Quy ước đặt tên Branch

Cấu trúc chuẩn:
```text
<type>/<member>-<mo-ta-ngan-kebab-case>
```

- **`<type>`:**
  - `feat`: viết code/module/notebook mới
  - `exp`: chạy thực nghiệm, thêm kết quả/biểu đồ vào `results/`
  - `fix`: sửa lỗi code, parser, bug notebook
  - `docs`: cập nhật `README.md`, dàn khung IMRaD, nhật ký thực nghiệm
  - `test`: bổ sung unit test
- **`<member>`:** `tv1`, `tv2`, `tv3` (hoặc tên không dấu viết thường)
- **Ví dụ chuẩn:**
  - `feat/tv1-gsm8k-pipeline`
  - `exp/tv1-arithmetic-scaling`
  - `feat/tv2-commonsense-loaders`
  - `exp/tv2-ablation-and-robustness`
  - `feat/tv3-symbolic-ood-eval`
  - `exp/tv3-error-analysis-50`
  - `docs/tv3-gap-analysis`

> **Quy tắc vàng:** **Không commit trực tiếp lên `main`**. Mọi thay đổi đều làm trên nhánh riêng rồi mở Pull Request (PR) vào `main`.

---

## 3. Quy ước đặt tên Commit (Conventional Commits)

Cấu trúc chuẩn:
```text
<type>(<scope>): <mô tả ngắn gọn, bắt đầu bằng động từ nguyên thể>
```

- **Các `<type>` hay dùng:** `feat`, `exp`, `fix`, `docs`, `refactor`, `test`, `chore`.
- **Các `<scope>` gợi ý:** `tv1`, `tv2`, `tv3`, `prompts`, `evaluator`, `arithmetic`, `commonsense`, `ablation`, `symbolic`, `report`.
- **Ví dụ tốt:**
  - `feat(tv1): load 200-sample GSM8K subset with seed 42`
  - `exp(tv1): log Qwen2.5-7B standard vs CoT results on GSM8K`
  - `fix(evaluator): handle LaTeX boxed numbers in extract_answer`
  - `exp(tv2): add equation-only and variable-compute ablation results`
  - `docs(tv3): update gap analysis table with GSM8K error counts`
- **Tránh:** `update`, `fix bug`, `final`, `asdf`, hoặc dồn toàn bộ bài làm vào 1 commit duy nhất sát giờ nộp.

---

## 4. Luồng làm việc hàng ngày (6 bước)

```bash
# Bước 1: Luôn cập nhật nhánh main mới nhất trước khi tách nhánh
git checkout main
git pull origin main

# Bước 2: Tạo nhánh mới cho đầu việc của bạn
git checkout -b feat/tv1-gsm8k-pipeline

# Bước 3: Code / chạy notebook / cập nhật kết quả
# ... làm việc trên file thuộc phần của mình ...

# Bước 4: Chạy test kiểm tra trước khi commit
python -m unittest discover -s tests -v

# Bước 5: Stage và commit theo từng mốc nhỏ rõ ràng
git status
git add src/ notebooks/01_tv1_arithmetic_reasoning.ipynb
git commit -m "feat(tv1): add GSM8K subset loader and evaluation loop"

# Bước 6: Push nhánh lên GitHub
git push -u origin feat/tv1-gsm8k-pipeline
```

Sau Bước 6, vào GitHub bấm **Compare & pull request** để tạo PR vào `main`.

---

## 5. Quy chuẩn Tạo & Merge Pull Request (PR)

### Tiêu đề PR
Giống định dạng commit, ngắn gọn và có mã thành viên:
- `[TV1] feat: implement GSM8K & SVAMP evaluation pipeline`
- `[TV2] exp: run Commonsense & Ablation study on Qwen2.5-7B`
- `[TV3] exp: add Symbolic OOD results & 50-sample error analysis`

### Mẫu nội dung PR (Copy dán vào ô Description trên GitHub)
```markdown
## Mục tiêu
- Mô tả ngắn PR này giải quyết việc gì (liên kết phần nào trong `docs/work_division_3_members.md`).

## Thay đổi chính
- [ ] File/module đã thêm hoặc sửa: `...`
- [ ] Kết quả thực nghiệm (nếu có): Model `...`, Accuracy Std `...%` → CoT `...%`.

## Kiểm tra trước khi merge
- [ ] Đã chạy `python -m unittest discover -s tests -v` (PASS).
- [ ] Không commit API key (`.env`), dữ liệu thô nặng (`data/raw/`) hoặc file rác.
- [ ] Không sửa nhầm notebook của thành viên khác.
```

### Quy tắc Review & Merge
- Ít nhất **1 thành viên khác** đọc lướt diff và bấm **Approve** trước khi merge.
- Khi bấm Merge trên GitHub, chọn **Create a merge commit** (khuyên dùng) để giữ nguyên đầy đủ từng commit tiến trình của tác giả trong lịch sử repo.
- Sau khi merge xong, xóa nhánh cũ trên GitHub và pull `main` về máy:
  ```bash
  git checkout main
  git pull origin main
  git branch -d feat/tv1-gsm8k-pipeline
  ```

---

## 6. Mẹo tránh Conflict cho nhóm 3 người

1. **Mỗi người chỉ sửa đúng notebook của mình:**
   - TV1 → `notebooks/01_tv1_arithmetic_reasoning.ipynb`
   - TV2 → `notebooks/02_tv2_commonsense_and_ablation.ipynb`
   - TV3 → `notebooks/03_tv3_symbolic_ood_and_error_analysis.ipynb`
2. **Tách file log kết quả riêng trước khi gộp:**
   - TV1 lưu `results/tv1_*.json`, TV2 lưu `results/tv2_*.json`, TV3 lưu `results/tv3_*.json`.
   - Khi cập nhật `results/reproduced_metrics.json`, chỉ sửa đúng block benchmark của mình hoặc để TV3 tổng hợp vào `reproduced_metrics.json` rồi chạy `python scripts/generate_comparison_table.py`.
3. **Nếu lỡ gặp conflict khi tạo PR:**
   ```bash
   git checkout main
   git pull origin main
   git checkout <ten-nhanh-cua-ban>
   git merge main
   # Mở file bị conflict trong VS Code, chọn phần giữ lại, lưu file rồi chạy:
   git add .
   git commit -m "chore: resolve merge conflict with main"
   git push
   ```
