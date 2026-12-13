# CK_HTTM · Thay đổi so với sáu gói đã bàn giao trước

Đã đọc đủ 8 mục trong README đề xuất. Điểm bắt đầu là bản tích hợp 57 file. Trước khi sửa, năm ZIP thành phần đã được đối chiếu theo đường dẫn và nội dung với ZIP đầy đủ và cây source. Bản cập nhật có **62 file**, thêm 5, sửa 23 và giữ nguyên nội dung 34 file. Các ZIP được đóng gói lại từ cùng một cây nguồn.

## Các quyết định sau đối chiếu

| Đề xuất | Quyết định trong source | Lý do hoặc giới hạn |
|---|---|---|
| Qwen2.5 Base, 4 benchmark, 6.000 lượt | Giữ 5 kích thước, 14 tổ hợp, 28 cấu hình | Có thể dùng một notebook tổng hoặc ba notebook chọn từng phần của cùng ma trận |
| CoT + External Calculator | Hậu xử lý CPU trên mọi dòng GSM8K CoT đã chấm, lưu bảng và audit riêng | Appendix B/Bảng 1 tính lại phương trình và truyền giá trị sang phương trình sau; thêm lượt sinh sẽ thay đổi đối tượng so sánh |
| Greedy với temperature=0 | Dùng do_sample=False, num_beams=1; bỏ tham số temperature | Temperature điều khiển sampling |
| Dừng ở dòng trống | Giữ lời giải nhiều đoạn. Chỉ dừng khi gặp EOS, đầu dòng Q:/Question: hoặc đạt trần token | Dòng trống có thể nằm giữa hai bước CoT |
| 32 token Standard, 256 token CoT | Khai báo rõ từng method trong YAML, giữ trần bằng nhau cho mỗi benchmark | Giảm nhiễu do ngân sách đầu ra; pilot báo tỷ lệ chạm trần của từng method |
| Batch 4–8 trên T4 | Từng cell pilot bắt đầu ở 1, thử tối đa 2 cho 7B/14B, tối đa 4 cho các model còn lại; main dùng kết quả pilot | Giữ NF4/FP16, left-padding, attention mask và device map hiện có. Trần thăm dò khác tốc độ hay bộ nhớ đã đo |
| Exemplars “nguyên bản” | Giữ bộ 8/7/4/8 của CKdemo, công bố các hiệu chỉnh | Đối chiếu Bảng 20/24/22/23. Lời giải ví dụ con cáo trong Bảng 24 chỉ ra phương án (c), nhãn in là (b); cả hai prompt của nhóm giữ (c) |
| Tổng hợp CSV và Git | Gộp từ JSONL có manifest, tính lại CSV/CI/McNemar trên CPU; PR vào main | Cộng hoặc lấy trung bình ba tỷ lệ Accuracy sẽ mất mẫu số, cặp ID và trạng thái hoàn thành |
| IMRaD, bảo vệ và nộp | Đưa quy cách báo cáo, slide, demo, GitHub và thư mục nộp vào README | Lịch triển khai ba ngày và hạn nộp 20:00 ngày 13/12 trong tài liệu nhóm là hai mốc riêng |

## File thêm

| Đường dẫn | Người phụ trách | Công dụng |
|---|---|---|
| `src/arithmetic/calculator.py` | TV1 | Parser số học, truyền kết quả đã sửa, bản ghi audit, lệnh chạy độc lập trên log |
| `tests/test_calculator.py` | TV1 | Kiểm tra phép nối nhiều bước, phân số, âm, trường hợp mơ hồ và bảo toàn kết quả gốc |
| `analysis/merge_results.py` | Tích hợp | Xác minh ba gói, chấm đối chiếu theo ID và sinh báo cáo nhóm trên CPU |
| `tests/test_merge.py` | Tích hợp | So A/B, kiểm lỗi thiếu/trùng/corrupt/khác protocol, phần mềm và xuất dở dang |
| `docs/update_notes.md` | Tích hợp | Nhật ký thay đổi, kiểm thử và giới hạn xác minh |

## File sửa

| File | Thay đổi |
|---|---|
| `README.md` | Sử dụng kế hoạch nhóm làm cơ sở, bổ sung cách A/B, Calculator, Git, IMRaD, demo và quy định nộp |
| `analysis/report.py` | Dùng chung bộ tổng hợp cho một run hoặc ba export; thêm CSV chi tiết và bảng Calculator |
| `configs/base.yaml` | Hạn batch thăm dò theo model; 7 mẫu pilot để thử 1/2/4 trên cấu hình phù hợp |
| `configs/arithmetic.yaml` | Đặt trần Standard/CoT tường minh cho GSM8K |
| `configs/commonsense.yaml` | Đặt trần Standard/CoT tường minh cho CSQA |
| `configs/symbolic.yaml` | Đặt trần riêng cho Last Letter và Coin Flip |
| `docs/experiment_design.md` | Giao thức token, pilot, tiêu chí dừng và quy tắc chấm Calculator |
| `docs/file_ownership.md` | Gán đầy đủ 62 đường dẫn cho base/TV1/TV2/TV3/tích hợp |
| `docs/git_workflow.md` | Quy trình main + bốn feature, test, stage, commit, push và PR từng người |
| `docs/kaggle_guide.md` | Chạy notebook cá nhân/tổng, xuất, phục hồi và gộp offline; thao tác với dữ liệu cũ |
| `docs/paper_comparison.md` | Bổ sung Table 1/Calculator và điều kiện diễn giải các kết quả đối chiếu CSQA |
| `docs/work_division_3_members.md` | TV1 nhận Calculator; điều phối xác minh cách A/B; chia phần bảo vệ |
| `notebooks/01_arithmetic.ipynb` | Pilot trên Kaggle, smoke CPU độc lập, test Calculator, đường dẫn export |
| `notebooks/02_commonsense.ipynb` | Pilot trên Kaggle và hướng dẫn xuất kết quả CSQA |
| `notebooks/03_symbolic.ipynb` | Pilot trên Kaggle và hướng dẫn xuất cả hai benchmark ký hiệu |
| `notebooks/04_run_all_experiments.ipynb` | Chỉ dẫn riêng cho phương án A, hiển thị results ZIP và checkpoint ZIP |
| `src/core/archive.py` | Đóng gói kết quả, log, manifest và checksum riêng với file resume |
| `src/core/config.py` | Tra giới hạn token theo method; đọc được giới hạn dạng số của manifest cũ |
| `src/core/inference.py` | Dừng theo ranh giới câu hỏi trên từng hàng; nhận cả chữ thường và giữ dòng trắng |
| `src/core/interfaces.py` | Chia sẻ quy tắc ranh giới giữa generation và parser |
| `src/experiment_runner.py` | Pilot đo batch trước main, ghi tham số thực chạy, xuất gói kết quả, chuẩn hóa hash giữa Windows/Linux |
| `tests/test_integration.py` | Kiểm tra trần token cho từng cặp và batch sau OOM của 14B với backend kiểm thử |
| `tests/test_model_loader.py` | Regression test cho dòng trống, câu hỏi mới và Q: ở giữa câu |

## Kiểm thử đã thực hiện

| Môi trường | Kiểm tra | Kết quả |
|---|---|---|
| Thư mục mới, chỉ giải nén gói 00 | Unit test base | 2/2 |
| Ba thư mục riêng, lần lượt 00+01, 00+02, 00+03 | Unit test và chạy các ô notebook cá nhân ở CPU_CHECK | 15/15, 7/7, 7/7; cả ba notebook hoàn thành |
| Ghép gói 00–04 | Chạy toàn bộ unittest | 36/36 |
| Giải nén riêng gói 05 | Toàn bộ unittest và kiểm tra notebook 04 gọi đúng runner bằng mock | 36/36; đường dẫn và nội dung 62 file khớp từng byte với năm gói ghép |
| CPU, dữ liệu và backend test trong thư mục tạm | So A và B trên cùng fixture | Bảng Accuracy, paired comparison, OOD và Calculator trùng từng byte; hash tập mẫu từng task giống nhau |
| CPU, mã gốc và mã mới trong hai tiến trình | Tạo checkpoint kiểm thử bằng bản 57 file, dùng REPORT_ONLY bản mới và gộp ba gói | Giữ đủ 48 bản ghi kiểm thử; chỉ dùng CPU để chuyển đổi và tổng hợp |
| CPU, GSM8K test gốc 1.319 câu và bộ sinh Symbolic | So mẫu main trước/sau đổi số câu pilot | Cùng 300 câu GSM8K và cùng 150 câu ở mỗi benchmark Symbolic |

Các số 36/36 và 48 ở trên mô tả kiểm thử phần mềm. Tải model/dataset qua Hub trong Kaggle, tốc độ thật, VRAM thật (đặc biệt 14B), mức cải thiện Accuracy và số cấu hình hoàn tất chỉ xác định từ pilot/inference trên GPU được cấp. README và các gói source không kèm điểm thí nghiệm của nhóm.
