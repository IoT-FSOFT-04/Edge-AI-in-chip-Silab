# Bộ feature KWS đã chuẩn hóa — 30/11/2026

## Đầu vào training
Dùng `train/X_normalized_float32.npy` và `train/y.npy`.
Feature đã chuẩn hóa mean/std từng WAV 2 giây bằng C/C++ Silicon Labs.
Không chia 128/255, không chuẩn hóa lần hai, không ép int8.
Bộ mới thay quy ước training int8 ngày 29/11; không trộn bộ baseline cũ vào đây.

| Split | Shape X | Kiểu X | Shape y | Kiểu y |
|---|---|---|---|---|
| train | [596, 199, 68] | float32 | [596] | int32 |
| evaluation | [15, 199, 68] | float32 | [15] | int32 |

Mỗi mẫu: 32.000 PCM → 199 frame × 68 Mel. Thêm trục kênh thành [N,199,68,1].
Chưa train, đánh giá accuracy, convert/quantize model hoặc tích hợp firmware.

## Số lượng và nhãn

| ID | Nhãn | WAV nguồn | PCM nguồn duy nhất | Train | Copy thêm | Evaluation |
|---:|---|---:|---:|---:|---:|---:|
| 0 | BAT_DEN | 77 | 55 | 70 | 0 | 7 |
| 1 | TAT_DEN | 66 | 41 | 70 | 4 | 0 |
| 2 | TANG_DO_SANG | 78 | 47 | 70 | 0 | 8 |
| 3 | GIAM_DO_SANG | 55 | 40 | 70 | 15 | 0 |
| 4 | MO_REM | 60 | 40 | 70 | 10 | 0 |
| 5 | DONG_REM | 50 | 25 | 70 | 20 | 0 |
| 6 | UNKNOWN | 106 | 106 | 106 | 0 | 0 |
| 7 | SILENCE | 59 | 28 | 70 | 11 | 0 |

Train 596, evaluation 15, copy thêm 60.
Mỗi nhãn thường có 70 mẫu train; UNKNOWN giữ toàn bộ nguồn.
Seed 20261129. Giữ nhãn thư mục nguồn; chưa kiểm tra ngữ nghĩa bằng nghe.
Chia nhóm PCM trước khi copy; không có PCM trùng giữa train/evaluation.
Copy không tạo quan sát mới. WAV nguồn cũng có bản trùng: dùng group_id=pcm_sha256
khi chia validation, không dựa riêng vào added_train_copy.

Chỉ một người nói; evaluation chỉ có phần dư BAT_DEN và TANG_DO_SANG, không
đại diện đủ 8 lớp hoặc người nói mới. Nhãn có số lượng khác nhau vẫn có thể train;
người train cần xem phân bố lớp và cách lấy mẫu. Không gán feature weights bằng tay.

## DSP và normalization

PCM s16le mono → DC notch → frame/Hann → FFT → power/Mel/sqrt →
noise reduction → log uint16 → **SDK mean/std float32**.

| Thông số | Giá trị |
|---|---|
| Sample rate | 16000 Hz |
| Frame / hop | 20 / 10 ms |
| FFT | 512 |
| Số kênh Mel | 68 |
| Dải tần | 125–8000 Hz |
| Window | half_sample_shifted_Hann_Q12 |
| DC notch | Bật |
| Noise reduction | Bật |
| PCAN | Tắt |
| Log scale shift | 6 |
| Audio gain | 1 |

Giữ DSP cũ; không resample, crop, pad audio, peak normalization, augmentation.
Reset frontend ở đầu từng WAV. FFT zero-padding nội bộ là bước DSP riêng.
PCAN tắt và Audio Gain=1; gain cố định này không phải AGC.

Với raw spectrogram R, Z=(float(R)-mean(R))/std(R), tính population variance
trên toàn 13.532 phần tử của **một clip**, gồm cả time và Mel. Không tính theo
batch/dataset, không fit thống kê evaluation. Nếu std < 1e-6, trả zero.
Z không bị giới hạn [-1,1]; chỉ mean gần 0 và std gần 1 đối với mẫu không hằng.

Gọi nguyên hàm C `sli_fe_audio_mean_std_normalize_f32` của SDK AIML 3.0.2
qua adapter riêng `kws_normalize`. Helper đã được đọc/kiểm tra, không dùng
global microphone; implementation dùng float32 Welford và population variance.
Nguồn được pin bằng sources.sha256. Không viết lại DSP/normalization bằng Python.

MLTK standardize gọi normalize sau frontend. Khi bật center/std, MLTK dùng
NumPy float32 và chia std+1e-6; helper SDK chia std với nhánh std nhỏ.
Hai cách gần nhau, **không bit-exact**; kiểm thử tham chiếu dùng
atol=5e-4, rtol=5e-4. Bộ này chốt implementation SDK C.

Đầu vào normalization là uint16 **trước** dynamic int8 quantization. Không
chuẩn hóa X_int8 cũ đã bị clip/lượng tử hóa. Exporter giữ float32, bỏ raw uint16
và int8 chẩn đoán do CLI tạo tạm; package không có file data uint16.

Nguồn đối chiếu:
- [normalize.py](https://github.com/SiliconLabs/mltk/blob/master/mltk/core/preprocess/utils/normalize.py)
- [standardize](https://github.com/SiliconLabs/mltk/blob/master/mltk/core/preprocess/audio/parallel_generator/parallel_generator.py)
- [iterator](https://github.com/SiliconLabs/mltk/blob/master/mltk/core/preprocess/audio/parallel_generator/iterator.py)
- [Ví dụ frontend](https://github.com/SiliconLabs/mltk/blob/master/mltk/examples/audio_feature_generator.ipynb)
- [Quantized LSTM](https://github.com/SiliconLabs/mltk/blob/master/mltk/tutorials/quantized_lstm.ipynb)

## Đọc dữ liệu

Chạy đoạn sau từ gốc package. Đường dẫn manifest tính từ gốc package, không từ split.

```python
from pathlib import Path
import json
import numpy as np
dataset = Path(".").resolve()
split = dataset / "train"
X = np.load(split / "X_normalized_float32.npy", allow_pickle=False)
y = np.load(split / "y.npy", allow_pickle=False)
rows = [json.loads(s) for s in (split / "manifest.jsonl").read_text(encoding="utf-8").splitlines()]
assert X.dtype == np.float32 and X.shape[1:] == (199, 68)
assert np.isfinite(X).all() and len(X) == len(y) == len(rows)
assert all(int(y[i]) == r["label_id"] for i, r in enumerate(rows))
assert all(r["feature_index"] == i for i, r in enumerate(rows))
X_train = X[..., None]  # Đã chuẩn hóa, không chuẩn hóa lần hai.
print(X_train.shape, y.shape)
```

Mỗi split gồm X/y ghép, manifest và WAV của các bản ghi nguồn đúng một lần.
Các dòng `added_train_copy` dùng lại đường dẫn WAV của bản gốc; feature lặp chỉ
nằm trong hàng tương ứng của X, không có file feature riêng cho từng mẫu.
`label_map.json` là nguồn ID. Hàng thứ i của X/y/manifest cùng một mẫu.
Manifest giữ hash nguồn/PCM, chỉ số feature, nhãn, duration, frame, RMS,
clipping, warnings, speaker/session và nguồn copy. `checksums.json` bảo vệ tensor
ghép và các file package. `channels=68` là Mel, không phải microphone.
Các cảnh báo vẫn giữ để người train rà soát; không tự loại mẫu nhỏ tiếng hoặc đổi nhãn.

## Hợp đồng inference

training_input_contract.json là quy ước mới. EXAMPLE_INPUT_AUDIT.md ghi lịch sử
example int8 cũ; scale=1/zero-point=0 của model đó không ràng buộc model mới.

EFR sl_ml_audio_feature_generation_fill_tensor hiện chỉ hỗ trợ int8 và không
tự chuẩn hóa mean/std float32. Bật metadata samplewise_norm.mean_and_std đơn lẻ
không đủ. Khi tích hợp model mới cần adapter thực hiện:
1. Lấy raw spectrogram cửa sổ 2000 ms/199 frame.
2. Gọi cùng helper mean/std C với cùng thứ tự time/Mel.
3. Tensor float32: copy Z. Tensor int8: lượng tử hóa Z theo scale/zero-point
   **model mới**, kiểm tra rounding/clamping. Không dùng dynamic quantizer 40 dB cũ.
4. Đồng bộ 8 nhãn, metadata, trạng thái streaming/reset và warm-up.

Chưa chọn dtype tensor deployment, chưa sửa firmware. firmware_sample_length_ms=1000
và các trường samplewise gốc trong frontend_config là provenance example;
normalization trong cùng JSON mô tả bước PC mới, hợp đồng mới yêu cầu 2000 ms.
Chưa xác nhận bit-exact PC scalar/MCU ARM hoặc reset-per-WAV/streaming.
Normalization không thay khử nhiễu/dữ liệu nhiều người nói, chưa chứng minh tăng accuracy.

## Kiểm tra checksum

## Bảng định nghĩa file

| File / thư mục | Vai trò |
|---|---|
| train/ và evaluation/ | Hai tập tách theo nhóm PCM trước khi thêm copy |
| X_normalized_float32.npy | Feature float32 [N,199,68], đã chuẩn hóa từng mẫu |
| y.npy | Nhãn int32 [N], cùng thứ tự X và manifest |
| wav/<LABEL>/*.wav | WAV nguồn giữ một lần; các dòng copy dùng lại đường dẫn gốc |
| manifest.jsonl / manifest.csv | Nguồn, nhãn, hash, chỉ số feature, copy, warnings và đường dẫn từng mẫu |
| label_map.json / classes.yaml | Ánh xạ ID và danh sách nhãn |
| frontend_config.json | Cấu hình DSP và normalization thực tế |
| training_input_contract.json | Hợp đồng training/inference hiện hành |
| split_report.json | Số lượng, seed và quy tắc chia/copy |
| all_recordings_report.json | Kiểm kê WAV nguồn và cảnh báo |
| checksums.json | Hash các file package, không tự chứa hash của chính nó |
| sources.sha256 | Hash nguồn native/SDK dùng khi build |
| prepare_training_dataset.py | Script tạo bộ train/evaluation từ feature nguồn |
| validate_normalized_dataset.py | Kiểm tra bộ hiện tại; --baseline là tùy chọn |
| README_DATASET_TEMPLATE.md | Mẫu sinh README khi đóng gói |
| EXAMPLE_INPUT_AUDIT.md | Bằng chứng về example cũ, không phải quy ước training mới |

Luồng đóng gói: WAV gốc → kiểm tra PCM → DSP SDK → mean/std từng spectrogram →
551 feature nguồn → chia nhóm PCM → 596 train/15 evaluation. X/y giữ nguyên các
lần lặp train cần cho cân bằng lớp; WAV nguồn được lưu một lần và feature không
bị nhân đôi thành file riêng. Manifest, metadata và checksum giữ nguyên khả năng
truy vết. Không cần các bộ baseline cũ để đọc/kiểm tra bộ này.

### Chạy kiểm tra checksum

```python
from pathlib import Path
import hashlib, json
dataset = Path(".").resolve()
checks = json.loads((dataset / "checksums.json").read_text(encoding="utf-8"))
for name, expected in checks.items():
    assert hashlib.sha256((dataset / name).read_bytes()).hexdigest() == expected, name
print("Checksum hợp lệ:", len(checks))
```

Checksum không chứa chính nó. all_recordings_report.json kiểm kê nguồn;
split_report.json mô tả chia/copy. WAV gốc và Recorder được giữ nguyên.
