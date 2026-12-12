# Rà soát CKdemo và phạm vi chuyển sang Kaggle

Mốc đối chiếu là commit `f1043ecf592a383a6133dedd8c2632a32d11231d` của `viet0124/CKdemo`. Đã đối chiếu cây Git và các nhóm tệp source, prompt, test, notebook, config, kết quả mẫu, hướng dẫn và checklist nộp bài. Gói 05 là một phiên bản triển khai độc lập theo đặc tả mới. Các tệp nộp hành chính, ghi chú và lịch sử đóng góp cũ vẫn có thể tra tại repo nguồn. [CKdemo tại commit đối chiếu](https://github.com/viet0124/CKdemo/tree/f1043ecf592a383a6133dedd8c2632a32d11231d)

| Thành phần trước | Nhận xét khi đọc mã | Cách xử lý trong gói này |
|---|---|---|
| src/prompts.py | Có ví dụ và prompt cho nhiều task, ablation và annotator | Giữ bốn bộ ví dụ chính thành JSON theo owner; chuẩn hóa render Standard/CoT, giữ cùng thứ tự |
| src/symbolic_data.py | Có danh sách tên và quy tắc oracle; số lượng nhãn và trùng câu chưa được ràng buộc từng tầng | Dùng lại danh sách tên và quy tắc, bổ sung cân bằng, loại trùng, holdout và định danh |
| src/evaluator.py | Có normalize số và tùy chọn calculator; có đường trích số cuối | Chấm riêng theo loại đáp án, kiểm tra ngữ cảnh đáp án cuối; kết quả thiếu/sai định dạng vẫn được tính |
| src/llm_client.py, configs | Có mock và API tương thích OpenAI; thiết lập cần chọn model thủ công | Backend Transformers NF4 cho năm Qwen Base, revision cố định, batch, OOM và sharding |
| Notebook 01–03 | Có chế độ thử, dữ liệu minh họa và phần điền thông tin | Giữ vai trò notebook thành viên; tách CPU_CHECK; thêm notebook 04 để chạy cả ma trận |
| results, scripts | Có mốc bài gốc và chỗ điền kết quả nhóm | Chỉ giữ số tham chiếu đã đối chiếu; sinh kết quả nhóm từ SQLite sau inference |
| tests và docs | Có test offline, tài liệu Git và dàn ý IMRaD | Thêm test các điều kiện mới, checkpoint/restore, kiểm tra member ZIP và ma trận; mô tả trách nhiệm theo file |

Notebook Colab GSM8K cũ dùng Qwen Instruct, một benchmark và một cấu hình model. Nó phù hợp để học cách chạy một lượt thử. Gói Kaggle hiện tại dùng năm model Base, bốn benchmark, cùng estimator giữa hai phương pháp và protocol khác; đầu ra hai hệ thống được lưu riêng.
