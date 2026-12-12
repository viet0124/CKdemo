# Chạy thực nghiệm và tổng hợp kết quả trên Kaggle Free

## Chuẩn bị lần đầu

1. Đăng nhập Kaggle. Nếu tùy chọn GPU hoặc Internet yêu cầu xác minh tài khoản, làm theo hướng dẫn trên màn hình. Kiểm tra số giờ accelerator khả dụng trong tài khoản/Settings ở thời điểm chạy.
2. Tạo một Kaggle Dataset riêng tư cho source. Tải gói 05 hoặc nội dung giải nén, tạo version. Trên máy, mở ZIP để lấy `notebooks/04_run_all_experiments.ipynb`.
3. Vào **Code → New Notebook**. Dùng chức năng **Import/Upload Notebook** trong menu File để mở notebook 04. Chọn **Add Input** (có thể hiện là **Add Data**) và đính kèm dataset source. Import notebook và đính kèm source là hai thao tác riêng vì notebook gọi các module Python trong repo.
4. Mở **Settings**, bật **Internet**, chọn accelerator GPU miễn phí đang có, ưu tiên T4 × 2 nếu có sẵn. Với một GPU, runner vẫn dùng được các model vừa bộ nhớ. Auto device map có thể phân lớp lên hai GPU. Mỗi GPU giữ giới hạn VRAM riêng.
5. Trong ô đầu, để `SOURCE = ""` để tự tìm hoặc sao chép đường dẫn source từ bảng Input. Nếu có nhiều phiên bản, đặt đường dẫn chính xác tới thư mục chứa `configs/` hoặc file ZIP. Nhập `GPU_HOURS` bằng số giờ chạy khả dụng của **phiên hiện tại** (lấy mức thấp hơn giữa thời gian phiên và quota cho cấu hình GPU đó). Mặc định 3.0 là ví dụ.
6. Chọn `RUN_MODE = "FULL"` và **Run All**. Có thể chạy **Save Version → Save & Run All** để lưu output của một lượt chạy nền. Xác nhận các thiết lập Internet/GPU của version trước khi khởi động. [Tài liệu Kaggle Notebooks](https://www.kaggle.com/docs/notebooks)

## Chế độ chạy

| Mode | Hoạt động | Đầu ra cần đọc |
|---|---|---|
| SMOKE_TEST | 2 câu riêng mỗi benchmark, hai phương pháp, trên 0.5B và 14B nếu có trong config; so sánh single với batch | events.jsonl, report/smoke.jsonl |
| PILOT | Smoke và 7 câu pilot mỗi cấu hình; đo tốc độ, số token, VRAM, thời gian tải | pilot_budget.csv |
| FULL | Kiểm tra, pilot và lịch P0–P2, xen kẽ tối đa 16 mẫu mỗi phương pháp | report/accuracy_completion.csv |
| RESUME | Mở checkpoint cũ, kiểm tra hash, tiếp tục các ID còn thiếu | manifest.json, checkpoint.sqlite3 |
| REPORT_ONLY | Đọc checkpoint, lập bảng và vẽ hình trên CPU | report/ |

FULL tự chạy các bước chẩn đoán còn thiếu. Nếu 14B thiếu bộ nhớ, đọc `model_load_error`, dung lượng cache và device map trong log; runner tiếp tục các nhóm khả thi. Nếu khác phần cứng hoặc cấu hình số học, chạy sang output mới. Các cell có pilot chưa đủ cho cả hai phương pháp được ghi deferred.

## Ngân sách và thiết bị

Runner dành 25% thời gian đã nhập cho dao động tải, ghi kết quả và xuất checkpoint. Pilot đo riêng từng model × benchmark × method. `estimated_remaining_seconds` là số mẫu còn lại nhân thời gian trung bình mỗi mẫu. `seconds` của một dòng là thời gian generate của batch chia đều cho các câu trong batch. `peak_mib` là lượng bộ nhớ tối đa PyTorch cấp phát khi sinh trên từng GPU. Tốc độ pilot với bảy câu chỉ là ước tính; dùng cả thời gian tải model trong log để lập lịch. Runner kiểm tra hạn thời gian giữa các batch. Một lượt tải mạng hoặc một batch đang chạy có thể vượt mốc.

Kaggle cung cấp PyTorch/CUDA. Notebook cài các thư viện trong requirements.txt; Transformers, Accelerate, bitsandbytes và datasets có phiên bản đã chọn. Ô kiểm tra in GPU thực tế, nhật ký ghi Python, torch, CUDA, gói phần mềm, RAM và VRAM. Có thể chạy các lệnh chẩn đoán trong một ô Kaggle:

```python
import os, shutil, tempfile, torch
from importlib.metadata import version
print("CUDA", torch.version.cuda, "GPUs", torch.cuda.device_count())
for i in range(torch.cuda.device_count()):
    print(i, torch.cuda.get_device_name(i), torch.cuda.mem_get_info(i))
for pkg in ["torch","transformers","accelerate","bitsandbytes","datasets"]:
    print(pkg, version(pkg))
print("RAM bytes", os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES"))
print("Cache disk", shutil.disk_usage(tempfile.gettempdir()))
```

Nguồn tải là các shard trọng số gốc; NF4 giảm nhu cầu VRAM khi nạp. Riêng 14B cần khoảng 30 GB đĩa tạm cho trọng số và thêm chỗ trống cho tải/cache. Mỗi lần chỉ giữ một model, xóa cache tạm dành riêng cho model khi giải phóng. P2 có thể tải lại model đã dùng ở P0. Nếu có một ổ ghi được và đủ chỗ, đặt `os.environ["CK_WEIGHT_TMP"]` tới ổ đó trước khi gọi runner. Chỉ đặt `CK_KEEP_WEIGHTS=1` khi muốn tái dùng cache và có đủ đĩa cho nhiều model. Kiểm tra dung lượng trong cả giai đoạn tải. Việc cài đặt và truy cập Hub phụ thuộc Internet của phiên.

## Lưu, tải và khôi phục

- Từng câu đã chạy được commit bằng transaction vào SQLite. Khi runner qua điểm kiểm tra sau khoảng 4 phút, chương trình cập nhật `/kaggle/working/ck-full-checkpoint.zip`. Khi dừng có kiểm soát, runner xuất lại checkpoint, CSV, JSONL và biểu đồ. Giới hạn giờ nên thấp hơn hạn phiên để có thời gian xuất bản cuối.
- Trong phiên tương tác, mở Files/Output, làm mới danh sách và tải ZIP gần nhất về máy trong khi phiên còn hoạt động. Với lượt chạy nền đã lưu version, mở **Output** của đúng version rồi tải ZIP hoặc đính kèm output vào notebook mới. `/kaggle/working` là nơi tạm trong phiên; chỉ bản đã tải/lưu version có thể dùng sau khi phiên mất.
- Phiên mới: gắn lại source và output cũ, sao chép đường dẫn file `ck-full-checkpoint.zip` vào `RESTORE_ZIP`. Nếu Kaggle tự giải nén ZIP, dùng đường dẫn **thư mục chứa trực tiếp** `manifest.json` và `checkpoint.sqlite3`. Giữ `OUTPUT` ở vùng ghi được. Chọn `RESUME`, nhập số giờ còn lại, Run All.
- Muốn xem kết quả ở máy CPU, đặt `RUN_MODE = "REPORT_ONLY"`, trỏ vào checkpoint như trên. Có thể đọc CSV trực tiếp từ ZIP. Khi chương trình báo khác hash, đối chiếu source, dataset revision, model revision, seed, GPU và phiên bản thư viện. Dùng đúng môi trường cũ để nối lượt, hoặc mở thư mục mới cho một điều kiện khác.
- Trước khi trình bày, kiểm tra tổng số hoàn thành. Tối đa 6.000 dòng chính thức; smoke/pilot nằm trong file riêng. Bản đã giải nén còn chứa manifest với ID, gold, cấu hình, revision và dữ liệu sinh. Không đưa trọng số hay khóa truy cập vào Git.

## Phương án B · ba tài khoản Kaggle

Dùng cùng version của gói 05 trên từng tài khoản (hoặc cùng commit Git). Mỗi người thực hiện bước 1–5 ở trên, thay notebook 04 bằng notebook của mình. Giữ nguyên CONFIG_NAME, seed, model revision, token limits và source. Các notebook mặc định PILOT trên Kaggle và CPU_CHECK trên máy cá nhân. Nhập GPU_HOURS thật cho mỗi phiên.

| Người | Import notebook | Cấu hình | Chính thức | File cần tải từ Output |
|---|---|---|---:|---|
| TV1 | 01_arithmetic.ipynb | arithmetic.yaml | 3.000 | ck-arithmetic-results.zip |
| TV2 | 02_commonsense.ipynb | commonsense.yaml | 1.200 | ck-commonsense-results.zip |
| TV3 | 03_symbolic.ipynb | symbolic.yaml | 1.800 | ck-symbolic-results.zip |

1. **Run All** ở PILOT. Đọc pilot_budget.csv, events.jsonl và các output pilot. Quan sát selected_batch, tỷ lệ invalid/truncated và khả năng nạp 14B. Nếu phải thay đổi thiết lập nghiên cứu, cả nhóm cập nhật cùng phiên bản trước khi chạy main.
2. Đổi RUN_MODE thành FULL, giữ OUTPUT và Run All. Các phép đo pilot phù hợp đã hoàn thành được dùng lại. Nếu sang phiên mới, phục hồi checkpoint trước. Notebook 01 tự xuất thêm bảng Calculator khi tạo báo cáo.
3. Lưu version/output hoặc tải file khi phiên còn hoạt động. File *-checkpoint.zip dùng để tiếp tục tính toán. File *-results.zip chứa manifest, log, predictions.csv để lọc từng câu, predictions.jsonl có prompt đầy đủ, bảng Accuracy và các hình cho cấu hình đã chạy đủ. Gửi **một bản results mới nhất** của mỗi người cho điều phối. Chỉ còn checkpoint? Gắn checkpoint làm Input của đúng notebook, đặt RESTORE_ZIP và REPORT_ONLY, chạy CPU để xuất lại results.
4. Đặt ba results.zip cạnh nhau tại gốc repo tích hợp trên laptop. Nếu dùng Kaggle CPU, thay ba tên bằng đường dẫn thực tế trong bảng Input (đảm bảo có các tệp ZIP nguyên vẹn). Từ gốc repo chạy:

```sh
python -m pip install "PyYAML>=6,<7" "numpy>=1.24,<3" "matplotlib>=3.7,<4"
python -m analysis.merge_results ck-arithmetic-results.zip ck-commonsense-results.zip ck-symbolic-results.zip --out team_report
```

Lệnh đọc checksum, đối chiếu mã nguồn, YAML, model/dataset revisions, seed, ID và nội dung mẫu trong manifest, dựng lại prompt và kiểm tra lại nhãn được chấm. Sau đó tính lại tỷ lệ, CI, bootstrap và McNemar ở mức câu. Trùng vai trò, trùng ID trong một cấu hình, sai protocol hoặc khác phiên bản phần mềm tính toán sẽ báo lỗi trước khi xuất. Phần cứng có thể khác; đọc môi trường từng người tại sources/ và cờ trong team_manifest.json trước khi so sánh VRAM/tốc độ. Nếu một thành viên có output dở dang, công cụ vẫn ghi planned, evaluated, complete và số cặp thực tế, không điền kết quả cho câu chưa chạy. Nếu muốn cập nhật bản gộp sau khi có dữ liệu mới, dùng tên --out mới. Ba notebook riêng đã đủ; bước này chỉ dùng CPU.

## Đọc output cũ và Calculator riêng

Checkpoint từ bản đầu 57 file có thể mở ở REPORT_ONLY để xuất bảng Calculator và results.zip. Ba export từ cùng bản cũ có thể dùng chung lệnh gộp; giữ riêng báo cáo cho các bản đã thay đổi giao thức sinh. Khi cần tiếp tục inference dang dở của bản cũ, dùng source cũ để RESUME, sau đó dùng bản mới để lập báo cáo trên CPU. Với chỉ file predictions.jsonl và manifest.json của lượt Arithmetic đã lưu, dùng:

```sh
python -m src.arithmetic.calculator report/predictions.jsonl --manifest manifest.json --out calculator_cpu
```

Chạy lệnh từ gốc repo, thay hai đường dẫn bằng vị trí các file đã giải nén. Folder --out phải mới hoặc trống. Khi chỉ có CSV Accuracy, cần xin lại JSONL hoặc checkpoint vì tính lại phương trình và ghép cặp theo ID cần từng câu trả lời.
