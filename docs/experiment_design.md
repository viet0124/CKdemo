# Giao thức thực nghiệm

## Câu hỏi và đối chứng

Khi giữ nguyên trọng số, câu hỏi, ví dụ mẫu, thứ tự và giải mã, việc thêm lời giải trung gian vào ví dụ thay đổi tỷ lệ trả lời đúng bao nhiêu điểm phần trăm? Chạy trên năm kích thước của cùng họ Base để quan sát xu hướng và trên ba nhóm nhiệm vụ để kiểm tra phạm vi của hiệu ứng. Chỉ chạy inference; trọng số cố định.

| Ưu tiên | Tổ hợp | Lượt chính thức |
|---|---|---:|
| P0 | GSM8K, CommonsenseQA, Coin Flip × 0.5B/3B/14B × hai prompt | 3.900 |
| P1 | GSM8K × 1.5B/7B × hai prompt | 1.200 |
| P2 | Last Letter × 0.5B/3B/14B × hai prompt | 900 |

P3 dành cho một truy vấn mới nếu còn ngân sách sau P0–P2. Các biến thể equation-only, compute-only, CoT-after-answer thuộc nghiên cứu ablation số học (§3.3); thay người viết mẫu, thứ tự hoặc số shot thuộc robustness (§3.4). Muốn thêm P3, đóng băng cấu hình mới và xuất sang thư mục riêng. Kế hoạch dự phòng theo throughput/hạn mức; ghi mọi cấu hình dừng trước khi đủ mẫu.

## Dữ liệu, prompt và evaluator

| Benchmark | Tập chính thức của nhóm | Ví dụ mẫu | Quy tắc chấm |
|---|---|---:|---|
| GSM8K | 300 câu từ test của openai/gsm8k, config main | 8, Phụ lục G Bảng 20 | So phân số chính xác, chuẩn hóa số nguyên, âm, thập phân, dấu nghìn và một số đơn vị thông dụng |
| CommonsenseQA | 200 câu có nhãn từ validation của tau/commonsense_qa | 7, Bảng 24 | Chấp nhận A–E hoặc nội dung duy nhất trùng một phương án |
| Last Letter | 150 tên tái tạo, chia đều độ dài 2, 3, 4 | 4 mẫu hai từ, Bảng 22 | So chuỗi chữ cái cuối theo thứ tự, không phân biệt hoa thường |
| Coin Flip | 150 câu tái tạo, chia đều số hành động 2, 3, 4 | 8 mẫu hai hành động, Bảng 23 | Bắt đầu mặt ngửa; số lần thực sự lật chẵn cho yes. Mỗi tầng có 25 yes và 25 no |

Dùng seed 42. Bộ đọc loại câu trùng nhau và trùng phần câu hỏi của exemplar trước khi lấy mẫu. Hai tập Hub dùng shuffle xác định rồi cắt thành main/pilot/smoke không giao nhau. Symbolic sinh task có nhãn bằng oracle, giữ duy nhất từng câu chữ và dùng chung bộ nhớ chống trùng cho cả ba phần. `pattern` mô tả cấu trúc flip/no-flip hoặc chuỗi chữ cái cuối để phân tích lặp cấu trúc. Phân bố tên của CKdemo hẹp hơn danh sách Name Census của bài gốc. Tập tự sinh có cùng quy tắc và độ dài, nhưng các hàng là mẫu mới. Manifest lưu cả ID, input, gold và lựa chọn, nên có thể kiểm tra trùng lặp hoặc tính lại nhãn.

Prompt dạng văn bản thuần `Q: … / A: …` vì mô hình là Base. Standard và CoT dùng cùng demo với cùng đáp án; CoT thêm lời giải của demo. Câu hỏi được đánh giá dừng ở `A:`. Giải mã greedy với attention mask, left-padding, KV cache, EOS hoặc đến ranh giới câu hỏi tiếp theo. Trần sinh là 256 token cho GSM8K, 128 cho CSQA/Last Letter và 160 cho Coin Flip ở cả hai phương pháp. Đây là các giới hạn vận hành của nhóm.

Bộ chấm chỉ đọc phần sinh mới của model, dừng trước câu hỏi kế tiếp, ưu tiên sau cụm đánh dấu đáp án; cũng nhận dạng đáp án ngắn đứng độc lập. Các câu có nhiều con số mà không xác định được đáp án cuối được đánh dấu invalid. Bộ chấm nghiêm có thể bỏ sót cách diễn đạt hợp lệ. Đọc `error_review.csv` để ghi chú đánh giá thủ công, giữ điểm tự động ban đầu. Đầu ra kết thúc vì trần token luôn có cờ `truncated`; một đáp án trích được vẫn được chấm. Trường hợp không sinh nội dung có nhãn `empty`. Kiểm tra tỉ lệ invalid, trống và truncation khi giải thích chênh lệch.

## Mô hình và nguồn

Các ID có dạng `Qwen/Qwen2.5-<kích thước>`. Revision đầy đủ được ghim tại `configs/base.yaml`. Model Hub công bố trọng số safetensors. Tải trọng số và đo tốc độ trên GPU là bước xác minh của Kaggle pilot.

| Base | Git revision rút gọn | License hiển thị trên Model Hub |
|---|---|---|
| 0.5B | 060db649 | Apache-2.0 |
| 1.5B | 8faed761 | Apache-2.0 |
| 3B | 3aab1f19 | Qwen Research |
| 7B | d1497293 | Apache-2.0 |
| 14B | 97e1e763 | Apache-2.0 |

[Qwen 0.5B](https://huggingface.co/Qwen/Qwen2.5-0.5B) · [1.5B](https://huggingface.co/Qwen/Qwen2.5-1.5B) · [3B và license](https://huggingface.co/Qwen/Qwen2.5-3B/blob/main/LICENSE) · [7B](https://huggingface.co/Qwen/Qwen2.5-7B) · [14B](https://huggingface.co/Qwen/Qwen2.5-14B) · [GSM8K](https://huggingface.co/datasets/openai/gsm8k) · [CommonsenseQA](https://huggingface.co/datasets/tau/commonsense_qa)

Dùng bitsandbytes NF4 4-bit, double quantization và FP16 compute cho cả năm model. T4 hỗ trợ FP16. Pilot bắt đầu từ batch 1 ở từng cấu hình, tăng thử 1 → 2 → 4 trong giới hạn cấu hình; riêng 7B/14B có trần thử là 2. FULL dùng batch pilot đã kiểm chứng cho chính model/benchmark/method đó; giảm đôi khi OOM. Nếu smoke/pilot báo sai khác, xem log; khi đối chứng trong pilot cho đáp án khác giữa single và batch, FULL dùng batch 1. Mỗi hàng lưu batch thực tế. Automatic device map phân bổ theo bộ nhớ trống từng GPU và chừa chỗ cho cache; model load lỗi được ghi riêng. Một cấu hình khác dtype/quantization cần output và phân tích riêng. [Hugging Face Transformers](https://huggingface.co/docs/transformers/v4.57.1/en/quantization/bitsandbytes)

## Báo cáo khoa học

- Accuracy = số đúng / số có lượt sinh. Invalid, rỗng và trả lời sai đều ở mẫu số. Lỗi hạ tầng giữ trong bảng riêng, số dự kiến và số đã sinh hiển thị cạnh nhau. `incorrect` gồm cả invalid, `wrong` đếm đáp án hợp lệ nhưng sai.
- Wilson 95% cho từng tỷ lệ. So Standard và CoT bằng hiệu số đúng/sai ghép cặp theo ID, bootstrap 2.000 lần (seed 42) cho khoảng 95%, McNemar exact hai phía trên cặp bất đồng. Cột gain tính bằng điểm phần trăm. Với kết quả thiếu, giữ số cặp chung và nhãn incomplete. Phần so sánh chính dùng cấu hình chạy đủ.
- Kiểm định theo nhiều benchmark/model/độ dài làm tăng xác suất dương tính giả. Báo p thô, khoảng ước lượng, số cặp bất đồng và nhãn thăm dò; dùng Holm nếu nhóm chọn đưa ra kết luận từ nhiều kiểm định đồng thời. Với mẫu Symbolic chia sẻ pattern, giả định độc lập giữa câu có thể lạc quan; CI là mô tả ở mức câu trên bộ sinh này.
- Bảng `symbolic_pattern_counts.csv` liệt kê số mẫu theo cấu trúc; bảng `symbolic_ood_drop.csv` ghi mức giảm OOD. Độ suy giảm OOD tính bằng accuracy ở độ dài 2 trừ accuracy ở 3 hoặc 4 trên cùng model, method và benchmark; giá trị âm có thể xảy ra. Không suy rộng từ 50 câu mỗi tầng. Các hình chỉ vẽ nhóm đã chạy đủ, có nhãn n và giữ trống tổ hợp thiếu.
- Mức điểm tuyệt đối chịu ảnh hưởng của họ model, pretraining, nguy cơ contamination, instruction tuning ở một số baseline, quantization, tập con và evaluator. So dấu và độ lớn của hiệu ứng kèm bất định. Khảo sát đến 14B chưa kiểm tra được nhận định về quy mô khoảng 100B trong nghiên cứu gốc.

## Quyết định từ proposal, đối chiếu khi chạy pilot

| Benchmark | Standard max_new_tokens | CoT max_new_tokens | Exemplars |
|---|---:|---:|---|
| GSM8K | 256 | 256 | Bảng 20, 8 ví dụ |
| CSQA | 128 | 128 | Bảng 24, 7 ví dụ |
| Last Letter | 128 | 128 | Bảng 22, 4 ví dụ |
| Coin Flip | 160 | 160 | Bảng 23, 8 ví dụ |

Giữ trần bằng nhau trong từng cặp để hạn chế nhiễu do ngân sách token bất đối xứng. Đây là trần tối đa; câu ngắn dừng ngay khi gặp EOS hoặc đầu câu hỏi kế tiếp. Greedy dùng do_sample=False, num_beams=1. Temperature là tham số lấy mẫu nên bỏ qua khi chạy greedy. Runner giữ dòng trống giữa các bước giải. Dấu Q: hoặc Question: chỉ kích hoạt khi bắt đầu dòng mới hoặc ở đầu phần sinh, cả khi dùng chữ thường. Bộ chấm và bước cắt đầu ra dùng cùng quy tắc. Từng phần tử trong batch được xử lý độc lập; input dùng left-padding, attention mask và phần token mới sau chiều dài input đã pad.

Pilot dùng 7 mẫu riêng mỗi cấu hình, cho phép thử tới 4 khi bộ nhớ đủ. Xem selected_batch, tested_batch, peak_mib, truncation_rate và invalid_rate của từng phương pháp. Kiểm tra trực tiếp log khi single/batch khác đáp án; dùng một cấu hình chốt trước khi chấm chính thức. Nếu cần đổi trần token, cả nhóm chỉnh chung YAML, kiểm tra lại pilot rồi dùng output mới. Bảng tóm tắt không suy luận được năng lực 100B từ model 14B.

## GSM8K · CoT + External Calculator

Theo Phụ lục B/Bảng 1, tính lại phép toán trong các phương trình của chuỗi đã sinh rồi chuyển kết quả sửa sang phương trình sau bằng đối sánh. Dự án dùng số hữu tỉ chính xác và chỉ cho phép số, dấu ngoặc, +, −, ×, ÷. Ví dụ khi CoT viết `2+3=4`, sau đó `4×2=9`, đáp số `9`, Calculator lần lượt tìm được 5, 10 và đáp số mới 10. Chỉ chuyển các **giá trị số nguyên vẹn** và cần có đáp số cuối trích được. Cùng một số có thể chỉ hai đại lượng khác nhau; khi phát hiện ánh xạ mâu thuẫn hoặc gặp cú pháp ngoài phạm vi, giữ dự đoán CoT ban đầu và ghi lý do. Đọc các phương trình đã áp dụng trong `report/calculator/predictions.jsonl` để rà soát trường hợp trùng số ngẫu nhiên.

Calculator chỉ đọc raw và đáp án do bộ chấm trích; gold chỉ dùng khi tính điểm. Không gọi model hoặc sửa hàng CoT/Standard gốc. Mỗi dòng GSM8K CoT đã chạy, kể cả invalid và không có phương trình, vẫn nằm ở mẫu số của bảng Calculator. Bảng accuracy riêng ghi số đã chạy/dự kiến, CoT, Calculator và chênh lệch điểm phần trăm; xem cột complete trước khi kết luận. Cách xử lý cú pháp/đáp số của nhóm là quy ước triển khai vì bài báo không đặc tả đầy đủ parser. [Wei et al., Appendix B, Table 1](https://arxiv.org/html/2201.11903v6)
