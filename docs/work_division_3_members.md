# Phân công thực nghiệm và minh chứng đóng góp

| Người | Nhánh | Câu hỏi nghiên cứu | Công việc thực tế trước PR | Sản phẩm sau lượt GPU |
|---|---|---|---|---|
| TV1 | feature/arithmetic | Mức chênh lệch Standard/CoT thay đổi thế nào qua năm kích thước trên GSM8K? | Kiểm tra ít nhất một đáp án số có đơn vị, một đáp án thiếu dấu kết thúc, kiểm tra lan truyền kết quả Calculator qua hai phương trình, so sánh batch với single và đọc device map 14B | Bảng scaling, CoT + External Calculator, lỗi số học, thời gian và VRAM |
| TV2 | feature/commonsense | Việc thêm lời giải vào ví dụ ảnh hưởng thế nào với CSQA? | Xác minh split validation có nhãn, đọc bảy exemplars, đối chiếu option text và chữ cái, kiểm tra dữ liệu giữ nguyên giữa hai phương pháp | Bảng scaling CSQA, các lỗi chọn nhãn, phân tích ví dụ bất đồng |
| TV3 | feature/symbolic | CoT có hỗ trợ tổng quát hóa từ độ dài 2 sang 3 và 4? | Đối chiếu oracle bằng tay, kiểm tra 25/25 Yes/No từng độ dài, thử ngắt và khôi phục checkpoint, kiểm tra một cặp cho McNemar | Bảng in-domain/OOD, hình, CI, ví dụ nhóm lỗi |
| Điều phối (một trong ba người) | feature/integration | Các so sánh có cùng mẫu, đúng ngân sách và truy nguyên được không? | Tích hợp sau ba PR, kiểm tra 28 cấu hình, thử Kaggle, phục hồi checkpoint, kiểm tra gói kết quả theo cách A/B trên CPU | Bảng hoàn thành, log thực, biểu đồ, so sánh với paper |

## Ai sửa file nào?

[Bảng từng file](file_ownership.md) liệt kê gói sở hữu, nhánh và người review. Khi cần thay đổi hợp đồng chung, báo tác động đến các module trong PR, nhờ người phụ trách liên quan review và chạy test tích hợp. Module dùng các kiểu `Sample`, `Prompt`, `GenerationResult`, `EvaluationResult` từ gói 00.

## Ghi nhận đóng góp thực tế

Mỗi người lưu lệnh đã chạy, một ví dụ đã kiểm tra, hành vi quan sát được, lý do thay đổi và commit/PR tương ứng. Nếu chỉ xác minh, ghi vai trò kiểm thử/review. Nếu có sửa hoặc bổ sung, chỉ stage những file liên quan và mô tả chính xác phần AI hỗ trợ. Người điều phối kiểm tra đối chiếu trước khi điền tên hoặc phần trăm đóng góp vào báo cáo.

## Trong 72 giờ

Ngày 1 dành cho ba nhánh chạy độc lập, thống nhất điều kiện chấm, smoke 14B và đo pilot. Ngày 2 ưu tiên P0, sau đó P1 rồi P2 theo ngân sách. Ngày 3 chốt checkpoint và phân tích theo số mẫu thực tế, cùng review bảng, log, hình và kết luận. Mốc thời gian phụ thuộc tốc độ đo được ở pilot.


## Phát triển trên nhánh và chạy thật

Cả ba PR cá nhân vào main; người tích hợp đưa PR feature/integration vào main sau khi các module đã được review. Ở phương án A, người vận hành dùng notebook 04 và chia bảng/log cho từng thành viên phân tích. Ở phương án B, mỗi thành viên dùng cùng một bản source tích hợp, chỉ chạy notebook của phần mình và gửi gói kết quả; người điều phối kiểm tra manifest rồi tổng hợp bằng CPU. Phân công viết IMRaD và demo theo đúng benchmark phụ trách. Chuẩn bị báo cáo chung trước cửa sổ nộp 20:00 ngày 13/12 (theo đề xuất của nhóm).
