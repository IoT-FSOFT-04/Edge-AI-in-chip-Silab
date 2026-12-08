# Dữ liệu âm thanh KWS và công cụ xử lý trên PC

## Bộ dữ liệu hiện hành
Người training dùng [kws_train70_normalized_20261130_compact](data/processed/kws_train70_normalized_20261130_compact/README.md).
Cửa sổ **2 giây**, feature **float32 đã chuẩn hóa**, mỗi mẫu [199,68].
Không dùng X_int8 cũ; không chuẩn hóa thêm hoặc chia 128/255.
Tên 20261130 là ngày xuất feature (30/11/2026), không phải ngày thu âm.

## Bảng định nghĩa thư mục

| Đường dẫn | Nội dung / vai trò |
|---|---|
| data/dataset/<LABEL>/*.wav | 551 WAV gốc, giữ nguyên để tái xuất và truy vết |
| data/processed/kws_all_normalized_20261130_compact/ | Feature gộp của 551 WAV, trước khi chia/copy; đầu vào cho script đóng gói |
| data/processed/kws_train70_normalized_20261130_compact/ | Bộ bàn giao hiện hành: 596 mẫu train, 15 mẫu evaluation |
| config/classes.yaml | Danh sách nhãn và định dạng audio |
| config/training_input_contract.json | Hợp đồng normalization, shape và yêu cầu inference |
| tools/audio_capture/ | GUI/CLI nhận PCM từ Recorder và lưu WAV; xem README trong thư mục |
| tools/feature_extraction/ | Extractor C/C++, CMake, script xuất/đóng gói/kiểm tra |
| EXAMPLE_INPUT_AUDIT.md | Bằng chứng cấu hình model example cũ, chỉ để tham khảo lịch sử |
| tests/ | Kiểm thử công cụ PC |

Hai thư mục có hậu tố `_compact` là luồng hiện hành. Chúng không lưu lặp từng
feature ngoài tensor X và không tạo thêm WAV cho các mẫu được lặp để cân bằng
train. Các gói normalized cũ đã được xóa; kết quả đánh giá lịch sử vẫn được giữ
trong báo cáo. WAV gốc vẫn nằm trong `data/dataset/` và cần được giữ để tái trích xuất.

Giá trị `seed=20261129` trong báo cáo chia dữ liệu là hạt giống để tái lập cách
chia mẫu, không phải tham chiếu đến gói normalized cũ đã xóa.

## Bảng định nghĩa file trong bộ bàn giao

| File / thư mục | Ý nghĩa và cách dùng |
|---|---|
| train/ | 596 hàng tensor để huấn luyện; các mẫu oversampling được lặp trong X/y |
| evaluation/ | 15 hàng tensor dành riêng cho evaluation |
| <split>/X_normalized_float32.npy | Tensor [N,199,68] đã chuẩn hóa; đầu vào training chính |
| <split>/y.npy | ID nhãn int32 [N], cùng thứ tự hàng với X |
| <split>/wav/<LABEL>/*.wav | WAV nguồn lưu mỗi bản ghi một lần; hàng train lặp dùng lại đường dẫn WAV gốc |
| <split>/manifest.jsonl | Một bản ghi mỗi mẫu: nhãn, nguồn, hash, copy, cảnh báo; đường dẫn tính từ gốc package |
| <split>/manifest.csv | Cùng thông tin dưới dạng bảng CSV |
| label_map.json | Ánh xạ tên nhãn sang ID; nguồn chuẩn để đọc y |
| classes.yaml | Danh sách lớp dùng khi xuất |
| frontend_config.json | Thông số DSP thực tế và bước normalization bổ sung |
| training_input_contract.json | Quy ước đầu vào training và yêu cầu tích hợp model mới |
| split_report.json | Số lượng, seed, cách chia nhóm PCM và copy |
| all_recordings_report.json | Kiểm kê toàn bộ WAV nguồn, trùng lặp và cảnh báo |
| checksums.json | SHA256 của các file package, không chứa chính nó |
| sources.sha256 | Hash mã nguồn DSP/adapter dùng để build native |
| README.md | Hướng dẫn bàn giao bằng tiếng Việt |
| README_DATASET_TEMPLATE.md | Mẫu dùng tạo README khi xuất lại |
| prepare_training_dataset.py | Script chia/copy/đóng gói, không train model |
| validate_normalized_dataset.py | Kiểm tra checksum, tensor, nhãn, normalization và trùng PCM |
| EXAMPLE_INPUT_AUDIT.md | Phân tích example cũ; không phải cấu hình training hiện hành |

Ở bản compact `kws_all_normalized`, X/y/manifest nằm ngay gốc; khi mọi WAV cùng
shape, feature của 551 mẫu được lưu thành các hàng trong tensor X
`X_normalized_float32.npy` (shape [551,199,68]), không có thêm `.npy` cho từng mẫu.
Manifest ánh xạ từng mẫu đến hàng feature tương ứng.
`dataset_report.json` là báo cáo nguồn và `tool/` chứa executable, source cùng
script để tái tạo. Các gói normalized không có hậu tố `_compact` đã được xóa;
đây không phải một tập train thứ hai để cộng thêm. Kết quả đánh giá lịch sử vẫn
được giữ trong báo cáo.

## Luồng xử lý đã dùng

1. **Thu âm** bằng firmware Recorder và GUI: PCM 16 kHz, mono, signed int16
   little-endian; lưu WAV 2 giây theo nhãn đã chọn.
2. **Kiểm tra WAV** bằng C/C++: định dạng/header/độ dài; ghi RMS, clipping,
   mean PCM và cảnh báo. Giữ nhãn nguồn; không tự relabel hoặc loại mẫu.
3. **Frontend SDK Silicon Labs**: DC notch → frame 20 ms, hop 10 ms →
   Hann Q12 → FFT512 → power → Mel filterbank/sqrt (68 kênh, 125–8000 Hz) →
   noise reduction → log fixed-point uint16.
4. **Normalization SDK C**: gọi sli_fe_audio_mean_std_normalize_f32 trên toàn
   spectrogram của từng WAV, trước dynamic int8 quantization.
   Z=(R-mean(R))/std(R), population variance; std < 1e-6 thì trả zero.
   Output float32 [199,68], không giới hạn [-1,1]. Không fit thống kê toàn dataset.
5. **Xuất toàn bộ nguồn**: 551 feature float32; Python chỉ điều phối/đóng gói,
   không tính FFT/Mel/normalization production. Raw uint16 và int8 chẩn đoán
   của CLI được bỏ sau khi xuất, không giữ trong feature dataset.
6. **Chia dữ liệu theo nhóm PCM** (SHA256), seed 20261129, rồi mới thêm copy
   từ train cho đủ 70 mỗi nhãn thường. UNKNOWN giữ toàn bộ 106 mẫu.
   Tổng train 596, evaluation 15; không có PCM trùng giữa hai tập.
7. **Bàn giao** X/y, WAV nguồn mỗi file một lần, manifest, metadata và checksum.
   Các feature lặp để cân bằng lớp chỉ được giữ trong hàng tương ứng của X.
   Khi train chỉ thêm trục kênh: X_train = X[..., None], thành [N,199,68,1].

Không crop/pad audio/resample/peak normalization/augmentation. Reset DSP mỗi WAV.
Audio Gain=1, PCAN tắt; noise reduction bật. Mean/std dùng Welford float32 của SDK,
khác nhẹ NumPy MLTK chia std+1e-6; không tuyên bố bit-exact giữa hai cách.
Giới hạn: một người nói, nhiều bản copy; evaluation chỉ có hai nhãn dư,
không đại diện đủ 8 lớp hoặc người nói mới. Normalization chưa được đánh giá accuracy.

## Tái xuất và kiểm tra
Chạy từ gốc project; output xuất/đóng gói phải là thư mục mới, không ghi đè.
Xem [hướng dẫn build/extract](tools/feature_extraction/README.md).
Kiểm tra bộ hiện hành (không cần các thư mục cũ):

```powershell
training_pc/.venv/Scripts/python.exe training_pc/tools/feature_extraction/validate_normalized_dataset.py --package training_pc/data/processed/kws_train70_normalized_20261130_compact
```

## Yêu cầu khi tích hợp về EFR32MG26

### Trạng thái model thử nghiệm

Đã có artifact model thử nghiệm DS-CNN: [checkpoint Keras](models/checkpoints/ds_cnn_minh/best.keras),
[model TFLite INT8](models/checkpoints/ds_cnn_minh/kws_int8.tflite) và
[metadata triển khai](models/checkpoints/ds_cnn_minh/deployment.json). Model đã
được chạy thử trên PC; xem [báo cáo 15 mẫu evaluation](reports/ds_cnn_minh_evaluation_20261201/README.md).
Kết quả này chỉ là thử nghiệm ban đầu trên hai nhãn có mẫu dư, không đại diện
cho độ chính xác đầy đủ của 8 lớp hoặc kết quả chạy trên MCU.

Đã bổ sung công cụ chạy thử model có sẵn trên các mẫu dư, không huấn luyện model:

```powershell
training_pc/.venv/Scripts/python.exe training_pc/tools/evaluate_kws.py --output training_pc/reports/ds_cnn_minh_evaluation_20261201
```

Output phải là thư mục mới. Script kiểm tra hash/nhãn, tái trích xuất từng WAV bằng
native CLI, lượng tử hóa theo tensor model rồi chạy TFLite trên PC. Xem
[báo cáo thử 15 mẫu evaluation](reports/ds_cnn_minh_evaluation_20261201/README.md).
Đây chỉ là kiểm tra hai nhãn có mẫu dư, không phải đánh giá đầy đủ 8 lớp.
Chưa biết lịch sử training của model để xác nhận tập này chưa từng được dùng
khi huấn luyện/chọn model. Các giới hạn về accuracy ở trên nói đến đánh giá toàn hệ thống.

Firmware example cũ dùng int8 99 frame và chưa được sửa. Model mới cần 199 frame/
2000 ms, 8 nhãn, cùng normalization và chính sách trạng thái DSP. EFR fill_tensor
cũ không tự áp dụng mean/std; cần adapter lấy raw và gọi cùng helper C.
Tensor float32 nhận Z; nếu dùng tensor int8 phải lượng tử hóa Z theo scale/zero-point
của model mới, không mặc định scale=1/zero=0 hoặc dùng dynamic quantizer 40 dB cũ.
Artifact model và chuyển đổi sang TFLite INT8 đã có. Tuy nhiên, mã/lịch sử
training chưa có trong project để tái lập hoặc xác nhận các mẫu evaluation chưa
từng được dùng khi train/chọn model. Model mới chưa được tích hợp vào inference
firmware, chưa xác nhận bit-exact PC/MCU và chưa chạy trên MCU.
