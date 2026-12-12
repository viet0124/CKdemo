# Đối chiếu với Wei và cộng sự

Bài báo xem xét liệu đưa các bước trung gian vào một số ví dụ trong prompt có giúp mô hình đã huấn luyện xử lý bài nhiều bước hay không. Nhóm tác giả khảo sát suy luận số học, thường thức và ký hiệu ở nhiều quy mô; họ dùng greedy decoding và không fine-tune cho các phép đo chính. Các đối chứng ở §3.3 hỏi liệu phương trình, thêm bước tính toán hoặc đặt lời giải sau đáp án có giải thích được mức tăng hay không. §3.4 thay cách viết, thứ tự và tập ví dụ để kiểm tra độ nhạy. [Bài báo và phụ lục](https://arxiv.org/html/2201.11903v6)

## Định danh phép đo

Số dưới đây là accuracy (%) **đã công bố của PaLM 540B** trừ dòng ghi rõ model khác. Con số xuất trong `paper_comparison.csv` của dự án có cột riêng cho model và kết quả nhóm.

| ID | Vị trí | Mục tiêu và benchmark | Standard → CoT gốc | Khả năng tái lập |
|---|---|---|---|---|
| A1 | §3, Hình 4, Bảng 2 | Scaling trên GSM8K | 17,9 → 56,9 | Phương pháp trên Qwen Base, năm kích thước |
| A1-C | Phụ lục B, Bảng 1 | GSM8K, sửa lỗi tính sau khi sinh | PaLM 540B: CoT 56,9 → CoT + Calculator 58,6 (+1,7 điểm) | Post-processing CPU trên đúng các hàng CoT đã lưu; xuất bảng độc lập |
| C1 | §4, Hình 7, Bảng 4 | Chọn đáp án CommonsenseQA | 78,1 → 79,9 | Phương pháp trên Qwen Base, ba kích thước |
| S1 | §5, Hình 8, Bảng 5 | Last Letter, 2 / 3 / 4 từ | 7,6 → 99,4 / 0,2 → 94,8 / 0,0 → 63,0 | Quy tắc tạo ground truth gần nguyên bản, dữ liệu tái tạo |
| S2 | §5, Hình 8, Bảng 5 | Coin Flip, 2 / 3 / 4 hành động | 98,1 → 100 / 49,3 → 98,6 / 54,8 → 90,2 | Đánh giá theo độ dài, dữ liệu tái tạo và cân bằng nhãn |
| A2 | §3.3, Hình 5, Bảng 6–7 | Equation-only và các đối chứng số học | LaMDA 137B trên GSM8K: equation-only 5,4%, CoT 14,3% | P3 tùy ngân sách, ngoài ma trận chính thức |
| R1 | §3.4, phụ lục A.2/H | Độ nhạy với tác giả, tập mẫu, thứ tự | Bảng 6 báo biến thiên qua nhiều seed của LaMDA | Có thể mở rộng, cần chạy điều kiện mới với manifest riêng |
| O1 | Phụ lục E.2 | Lặp đúng hệ thống suy luận PaLM 540B | Bài gốc dùng TPU v4, 192 chip | Ngoài khả năng phần cứng của thiết lập này |

## Các điều kiện ảnh hưởng đến diễn giải

| Tiêu chí | Bài báo | Dự án Kaggle | Ảnh hưởng |
|---|---|---|---|
| Họ và quy mô | GPT khoảng 350M, 1.3B, 6.7B, 175B; LaMDA khoảng 0.42B, 2B, 8B, 68B, 137B; PaLM 8B, 62B, 540B; UL2 20B và Codex (không công bố quy mô tại đây) | Qwen2.5 Base 0.5B–14B | Đường scaling khác họ và miền kích thước |
| Kiến trúc, dữ liệu huấn luyện, tuning | Nhiều họ với mục tiêu và dữ liệu khác nhau, gồm cả endpoint instruction-tuned | Một họ Base đã pretrained, dùng prompt completion | Khác tokenizer, năng lực nền và mức tiếp xúc với benchmark chưa xác định |
| Phần cứng và precision | TPU cho PaLM/LaMDA, GPT qua API | GPU Kaggle, 4-bit NF4, FP16 compute | Khả năng tải, độ chính xác số học và tốc độ khác |
| Mức bao phủ | 5 benchmark số học, 5 thường thức, 2 ký hiệu | 1 số học, 1 thường thức và cả 2 ký hiệu | Chỉ các nhiệm vụ được chạy mới cho bằng chứng |
| Split và kích thước | Đánh giá bộ benchmark của paper; ví dụ kinh điển GSM8K có 1.319 câu test | 300 GSM8K test, 200 CSQA validation; 50 câu mỗi độ dài Symbolic | Có sai số chọn mẫu; CSQA của nhóm phải ghi là validation |
| Few-shot, prompt | Appendix G; mỗi task dùng các ví dụ cố định; LaMDA còn trung bình qua 5 xáo trộn | Mẫu từ CKdemo, thứ tự cố định, dùng cùng ví dụ trong hai nhánh | Khác định dạng nhỏ và phân bố prompt |
| Ví dụ CSQA về con cáo | Lời giải chỉ natural habitat nhưng Bảng 24 in chữ (b), natural habitat nằm ở (c) | Giữ (c) của CKdemo ở cả Standard và CoT | Một sửa lỗi có chủ đích, cần công bố trong báo cáo |
| Symbolic | Last Letter dùng danh sách tên Name Census rộng; exemplar dài 2; đánh giá dài 2/3/4 | Dùng danh sách tên CKdemo, loại câu trùng, Coin Flip cân nhãn | Có thể lặp cấu trúc logic và từ vựng |
| Decoding và chấm | Greedy, so đáp án cuối; có thử calculator riêng | Greedy, exact match chuẩn hóa, giới hạn token từng task, evaluator ghi invalid | Bộ trích và truncation có thể ảnh hưởng điểm; dùng baseline không calculator |
| Thống kê và contamination | Tập benchmark, model và dữ liệu huấn luyện của giai đoạn bài báo | Mẫu rút gọn, bootstrap ghép cặp, Wilson, McNemar; chưa xác định lịch sử tiếp xúc dữ liệu của Qwen | Báo CI, cỡ mẫu và giới hạn kết luận |

## Cách điền kết luận sau khi chạy

1. Lấy file `report/paired_comparison.csv` từ checkpoint và lọc các dòng `complete=True`. So sánh gain, CI và số trường hợp chỉ một phương pháp đúng. Giữ nguyên cả hiệu ứng âm hoặc nhỏ.
2. Đọc `report/paper_comparison.csv`. So cùng benchmark/độ dài; tính chênh lệch mức tăng giữa nhóm và PaLM ở cột `difference_gain_pp`. Nêu khác biệt thiết lập trước khi diễn giải.
3. Với OOD, xem mẫu 2/3/4 riêng. Với phân tích lỗi, người phụ trách đọc câu hỏi, gold và raw output, sao chép bảng lỗi sang một file ghi chú riêng để giữ nhận xét sau lần xuất báo cáo tiếp theo, rồi ghi một ví dụ điển hình kèm ID và phân loại thủ công (tính nhầm, chọn sai thực thể, thiếu bước, sai định dạng…). Không suy ra lỗi tư duy chỉ từ cờ invalid.
4. Mỗi nhận xét ghi số câu, model, điều kiện, mức bất định. Phân loại kết luận thành xu hướng được củng cố, chưa đủ bằng chứng, khác xu hướng gốc hoặc ngoài phạm vi. Bảng/hình và log do runner sinh là nguồn dữ liệu cho báo cáo cuối kỳ.


## Chi tiết đối chiếu đề xuất của nhóm

PaLM 540B tăng 1,8 điểm trên CSQA, còn hàng GPT 175B giảm 6,0 điểm (79,5 → 73,5). Trên StrategyQA và Sports, mức tăng 9,2 và 14,9 điểm thuộc **PaLM 540B**. Hai benchmark này là P3 tùy tài nguyên. Với GSM8K, mốc so calculator là 58,6 so với 56,9 của CoT, còn 17,9 là Standard. Phụ lục B mô tả việc truyền số qua các phương trình bằng string matching. Parser của nhóm bảo toàn dòng gốc và lưu vết từng phương trình; kết quả cũng phụ thuộc phương trình model biểu diễn được và giới hạn của bộ trích.

Exemplars của bốn task đã đối chiếu các Bảng 20, 24, 22, 23. Cặp prompt dùng cùng demo và cùng đáp án; CKdemo chuẩn hóa dấu câu, nhãn kết và cách trình bày lựa chọn. Sai khác nhãn của ví dụ con cáo được ghi trong bảng trên. Trần token, quy tắc dừng mỗi dòng và batching là lựa chọn của hệ thống Kaggle. Số liệu về bộ nhớ, tốc độ và độ chính xác Qwen chỉ chốt sau lượt thật. [Các bảng của bài gốc](https://arxiv.org/html/2201.11903v6)
