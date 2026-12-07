# CK_HTTM — Tái lập thực nghiệm Chain-of-Thought

Đồ án cuối kỳ môn Các Hệ thống Thông minh. Nhóm tái lập một phần thực nghiệm của Wei et al. (2022), *Chain-of-Thought Prompting Elicits Reasoning in Large Language Models*, sử dụng Qwen2.5 Base để so sánh Standard Prompting và Chain-of-Thought Prompting.

**Trạng thái:** Đang phát triển, chưa có kết quả thực nghiệm GPU được xác nhận. Nhánh `dev` chứa phiên bản phát triển mới; `main` và `backup/old-structure` hiện giữ phiên bản cũ.

## Phân công

| Thành viên | Benchmark | Nhánh | Gói ZIP riêng |
|---|---|---|---|
| TV1 | GSM8K — Arithmetic | `feature/arithmetic` | `01_member_arithmetic.zip` |
| TV2 | CommonsenseQA | `feature/commonsense` | `02_member_commonsense.zip` |
| TV3 | Last Letter và Coin Flip | `feature/symbolic` | `03_member_symbolic.zip` |

Một trong ba thành viên kiêm tích hợp trên `feature/integration` (tạo sau khi merge các module).

## Bắt đầu

1. Nhận ZIP riêng và quyền truy cập repository.
2. Clone đúng nhánh đã tạo sẵn. Ví dụ TV1:

   ```bat
   git clone -b feature/arithmetic https://github.com/viet0124/CKdemo.git CKdemo-arithmetic
   cd CKdemo-arithmetic
   git status
   ```

   TV2 và TV3 thay tên nhánh và thư mục tương ứng.
3. Giải nén ZIP riêng vào gốc repository, giữ nguyên Base và tài liệu chung.
4. Đọc, kiểm tra và hoàn thiện code được giao; chạy unit test, ghi lại kết quả thực tế và phần AI hỗ trợ.
5. Commit và push bằng tài khoản cá nhân. Mở Pull Request với **base: dev**, compare là nhánh của mình.

## Tài liệu hướng dẫn

- [GitHub workflow và lệnh kiểm thử](docs/git_workflow.md)
- [Bảng sở hữu từng file](docs/file_ownership.md)
- [Phân công và kế hoạch thực nghiệm](docs/work_division_3_members.md)

## Kế hoạch thực nghiệm

Sau khi review và merge ba module vào `dev`, người điều phối tích hợp gói 04, chạy kiểm thử chung và thống nhất commit sử dụng trên Kaggle. Ưu tiên chạy notebook từng thành viên, lưu kết quả riêng; sau đó kiểm chứng notebook tổng (FULL nếu đủ ngân sách GPU). Tổng hợp và đối chiếu kết quả với paper; không cộng lẫn các lần chạy lặp lại. Cuối cùng review và merge `dev` vào `main`.

README này là hướng dẫn khởi động tạm thời, sẽ được thay bằng README đầy đủ khi tích hợp.
