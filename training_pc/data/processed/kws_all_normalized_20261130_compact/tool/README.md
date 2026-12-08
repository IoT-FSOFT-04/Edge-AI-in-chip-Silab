# Trích xuất feature KWS bằng lõi C/C++ Silicon Labs

## Cập nhật normalization 30/11/2026

Native CLI tạm xuất `.f32.npy` bằng `kws_normalize`, gọi nguyên helper SDK
`sli_fe_audio_mean_std_normalize_f32` trên raw spectrogram trước quantization.
Exporter gộp các mẫu cùng shape vào `X_normalized_float32.npy`; không lưu thêm
một file feature cho từng mẫu. Raw/int8 chẩn đoán bị bỏ sau xử lý. Đây là mở rộng
pipeline cũ, không thay DSP bằng Python.

Mean/std population tính trên toàn time × Mel của từng WAV; Welford float32,
std < 1e-6 trả zero. MLTK dùng NumPy và std+1e-6 nên không tuyên bố bit-exact.
Kiểm thử tham chiếu nằm trong test_extractor.py. Không đổi PCAN hoặc audio gain.

Chạy từ gốc project để tạo bộ mới (output phải chưa tồn tại):

```powershell
# Đổi cả hai tên output thành thư mục mới trước mỗi lần xuất.
training_pc/.venv/Scripts/python.exe training_pc/tools/feature_extraction/export_dataset.py --output training_pc/data/processed/kws_all_normalized_next
training_pc/.venv/Scripts/python.exe training_pc/tools/feature_extraction/prepare_training_dataset.py --features training_pc/data/processed/kws_all_normalized_next --dataset training_pc/data/dataset --output training_pc/data/processed/kws_train70_normalized_next
```

Handoff dùng README_DATASET_TEMPLATE.md và training_input_contract.json hiện hành.
Các ví dụ int8/raw phía dưới ghi lại CLI chẩn đoán và baseline lịch sử; không dùng
X_int8 cho training normalized. EFR fill_tensor cũ chưa tương thích; cần adapter
normalization và mapping theo tensor model mới khi tích hợp sau này.

## Nền tảng extractor và ghi chú baseline

Công cụ native Windows, không cần board. Không train, thiết kế model, đánh giá accuracy,
quantize model hoặc sửa Recorder. Python chỉ duyệt dataset, giữ nhãn, gọi executable,
đóng gói NPY/JSON/CSV; không tính frontend bằng Python, librosa hay scipy.

**Cấu hình hiện tại chỉ là điểm khởi đầu từ example**, chưa phải quyết định cuối cho KWS.
Thiếu dữ liệu nhãn không chặn export. Mỗi lần thêm WAV hoặc đổi cấu hình, xuất sang thư mục mới.

## Chạy trên máy hiện tại

Từ thư mục gốc repository, executable đã build tại
`training_pc/tools/feature_extraction/build/kws_features.exe`.

```powershell
# Xem cấu hình thực tế đã compile
& training_pc/tools/feature_extraction/build/kws_features.exe --config

# Một WAV; thư mục chứa output_prefix phải tồn tại, file đầu ra chưa tồn tại
& training_pc/tools/feature_extraction/build/kws_features.exe `
  training_pc/data/dataset/BAT_DEN/BAT_DEN_0001.wav `
  training_pc/data/processed/example_features

# Toàn bộ WAV; --output phải là thư mục MỚI
& training_pc/.venv/Scripts/python.exe `
  training_pc/tools/feature_extraction/export_dataset.py `
  --output training_pc/data/processed/kws_features_next

# Kiểm thử cấu hình baseline 20/10 ms, 16 kHz
& training_pc/.venv/Scripts/python.exe training_pc/tools/feature_extraction/test_extractor.py -v
```

CLI nhận `input.wav output_prefix [chunk_samples]`, trả thông số audio dạng JSON trên stdout,
lỗi trên stderr và exit code khác 0. Export trả 0 nếu xử lý hết WAV hợp lệ, dù còn thiếu nhãn;
trả 1 nếu có WAV bị từ chối hoặc PCM giống nhau nhưng khác nhãn. Không tự xóa hay ghi đè dữ liệu.
Dependencies của exporter/test chỉ `numpy`, `PyYAML` (đã có trong `.venv`).

## Build lại

Máy hiện tại có GCC/G++ x64 từ MSYS2 UCRT64, CMake và Ninja của Espressif.
Đây là build **Windows host**, không phải ARM firmware build.

```powershell
& C:/Espressif/tools/cmake/4.0.3/bin/cmake.exe `
  -S training_pc/tools/feature_extraction `
  -B training_pc/tools/feature_extraction/build -G Ninja `
  -DCMAKE_MAKE_PROGRAM=C:/Espressif/tools/ninja/1.12.1/ninja.exe `
  -DCMAKE_C_COMPILER=C:/msys64/ucrt64/bin/gcc.exe `
  -DCMAKE_CXX_COMPILER=C:/msys64/ucrt64/bin/g++.exe `
  -DCMAKE_BUILD_TYPE=Release `
  -DAIML_ROOT=C:/Users/Phong/.silabs/slt/installs/conan/p/aiml41a3bfdb2d14e/p `
  -DSDK_ROOT=C:/Users/Phong/.silabs/slt/installs/conan/p/simplf21f16a407b39/p
& C:/Espressif/tools/cmake/4.0.3/bin/cmake.exe `
  --build training_pc/tools/feature_extraction/build -j 8
```

Trên máy khác thay các đường dẫn; `SDK_ROOT` là Simplicity SDK 2026.6.2,
`AIML_ROOT` là extension AIML 3.0.2 theo `firmware/pkg.lock`. CMake tạo static library
`libsilabs_frontend.a` và executable `kws_features.exe`. Build/test hiện xác nhận trên MinGW GCC;
chưa xác nhận MSVC. Không cần cài TensorFlow để chạy tool này.

Sửa `profile.h` để thử cấu hình mới mà không sửa firmware/autogen, rồi chạy lại **configure + build**.
`kws_customize_config()` nhận bản sao cấu hình instance và cho phép sửa các trường frontend.
`--config`/`frontend_config.json` ghi giá trị sau override. Audio gain hiện yêu cầu 1.
FFT SDK chọn power-of-two từ độ dài frame, nên `fft_length` phải khớp; adapter kiểm tra điều này.
Đổi window/hop thì cập nhật các expected framing trong test baseline.

## Khảo sát SDK và lựa chọn API

Đã đối chiếu local MCP symbol search, source SDK được project resolve, và
[Silicon Labs Audio Feature Generator API](https://docs.silabs.com/machine-learning/3.0.2/aiml-reference-guide/ml-audio-feature-generation-efr)
cùng [shared fe_audio API](https://docs.silabs.com/machine-learning/latest/aiml-reference-guide/fe-audio).
Source cài trên máy là nguồn quyết định cho build; tài liệu online có thể thuộc bản khác.

| Thành phần cần khảo sát | Kết quả trong AIML 3.0.2 / project này |
|---|---|
| `sl_fe_audio.h` | `AIML_ROOT/feature_generator/audio/inc/sl_fe_audio.h`: struct config, API init/getters và helpers chung |
| `sl_fe_audio_config.h` | Không có file tên này trong audio component hiện cài; dùng `sl_fe_audio_inst_config.h` và header instance của project |
| `sl_fe_audio_instances.h/.c` | `firmware/autogen/`, instance `sl_fe_audio_keyword_spotting_on_off_v2_cfg` vẫn tồn tại |
| `sl_ml_audio_feature_generation.h/.c` | Tên implementation cũ không có trong component hiện cài; EFR32 dùng `src/sl_fe_audio.c`, toán chung dùng `src/sl_fe_audio_common.c` |
| Legacy config | `feature_generator/audio/config/sl_ml_audio_feature_generation_config.h/.cc` phục vụ compatibility; không dùng làm nguồn thông số chính |
| Generated parameters | `firmware/autogen/keyword_spotting_on_off_v2_generated_parameters.h` được include **trước** header instance config; giá trị generated ghi đè fallback 8 kHz |
| DSP | `AIML_ROOT/microfrontend/lib/*.c`, `AIML_ROOT/src/dsp/sl_ml_fft.cc`, CMSIS-DSP trong `SDK_ROOT/cmsis_dsp` |

`sl_ml_audio_feature_generation_frontend_init(config)` chỉ tạo frontend và ring buffers,
**không đọc WAV và không tự nạp PCM**. Trong EFR32 wrapper, đầu vào ring là
`sli_ml_audio_feature_generation_audio_buffer_write_chunk`, kiểm tra kích thước chunk,
nhân gain rồi cập nhật chỉ số. Đây là hàm `sli_*`; không dùng nó hoặc global frontend trong adapter.

Adapter riêng gọi API lõi đã khai báo trong SDK:
`FrontendPopulateState` → `FrontendProcessSamples` → `FrontendFreeStateContents`.
Vòng lặp xử lý đúng `num_samples_read` và copy `FrontendOutput.values` trước lần gọi kế tiếp.
Không liên kết `sl_fe_audio.c`, microphone driver, MicriumOS hoặc inference runtime vào tool production.

Riêng mã hóa feature dùng `sli_fe_audio_compute_dynamic_scale_range` và
`sli_fe_audio_dynamic_quantize_i8` (hoặc static quantizer) từ **source gốc**
`sl_fe_audio_common.c`. Đã đọc implementation và hợp đồng buffer/count/range trước khi dùng:
chúng không phụ thuộc microphone/global state; adapter truyền buffer tuyến tính với start=0.
Đây vẫn là helper nội bộ, không coi là ABI ổn định qua phiên bản; `sources.sha256` pin source/header
và exporter từ chối nếu source đổi sau configure. SDK upgrade cần review và test lại.

## DSP thực tế

| Bước | Source/hàm gốc |
|---|---|
| PCM | `main.cpp` đọc RIFF, kiểm tra PCM format 1 / mono / s16le / đúng sample rate; giữ nguyên samples |
| Pre-emphasis | Không có pre-emphasis trong pipeline khảo sát; không tự thêm |
| DC notch | `window.c` gọi `DcNotchFilterProcessSamples`; đây không phải pre-emphasis |
| Frame/window | `window.c`, `window_util.c`: `0.5 - 0.5*cos(2*pi*(i+0.5)/N)`, Q12; Hann dịch nửa mẫu, dù prose API ghi Hamming |
| FFT | `sl_ml_fft.cc`: CMSIS `arm_rfft_q15`, tự scale input và zero-pad FFT tới 512 |
| Power | `filterbank.c`: `FilterbankConvertFftComplexToEnergy` |
| Mel | `FilterbankAccumulateChannels` **rồi `FilterbankSqrt`**, không phải log-power Mel thay thế tùy ý |
| Noise/PCAN | `noise_reduction.c`, `pcan_gain_control.c`, theo enable flags |
| Log | `log_scale.c`, LUT/fixed-point correction theo SDK |
| Feature int8 | `sl_fe_audio_common.c`, dynamic scale 40 dB theo cấu hình; không quantize model |

Profile ban đầu: 16 kHz, 20 ms = 320 samples, hop 10 ms = 160 samples, FFT 512,
68 Mel channels từ 125–8000 Hz, DC notch 0.95 và noise reduction bật,
PCAN/activity detection tắt, log shift 6, gain 1. Tham số chi tiết có trong JSON.

SDK FFT header có nhánh desktop trỏ tới đường dẫn legacy TFLM không còn tồn tại trong package.
CMake tạo **bản header trong build/host**, giữ license và đánh dấu thay đổi để chọn struct CMSIS
đã có sẵn. Không sửa SDK, firmware hoặc autogen; không sửa công thức DSP.
CMSIS compile nhánh scalar C cho x64 qua `__GNUC_PYTHON__`; không dùng FFT khác.
`-fwrapv -fno-strict-aliasing` cho mã fixed-point; không dùng fast-math.
FFT SDK có singleton tables nên thư viện adapter chỉ hỗ trợ một luồng xử lý tại một thời điểm.

**Chưa chứng minh bit-exact với Cortex-M33**: CMSIS scalar và nhánh ARM DSP có thể khác rounding,
các bảng tính bằng libm host cũng cần đối chiếu. Các test hiện xác nhận host và chunk invariance;
không giả vờ đã so sánh board. Khi cần xác nhận deployment, đưa cùng PCM vào hai bên và so feature.

## Quy ước audio và tensor

- Giữ trọn mỗi WAV, không resample, trim silence, peak normalize, augmentation, crop hoặc pad audio.
- Reset DC/noise/frontend state ở đầu **mỗi WAV**; không để trạng thái clip trước rò sang clip sau.
- Chỉ xuất frame hoàn chỉnh: `T = 1 + floor((N - window_samples) / hop_samples)`.
  Phần đuôi chưa tạo được frame mới được ghi `unframed_tail_samples`.
- WAV 2 giây cho `[199, 68]`, WAV 1 giây cho `[99, 68]`; thứ tự time trước, Mel channel sau.
- Example firmware giữ cửa sổ 1000 ms / 99 frame. Export full clip 2 giây **không phải tensor
  drop-in cho model example**. Chưa tự quyết định crop 1 giây khi chưa biết vị trí từ khóa.
- `uint16` là output fixed-point sau log của SDK, không phải waveform và không phải dB float.
  `int8` dùng maximum của **toàn clip** để dynamic quantize. Nếu training chọn crop 1 giây,
  phải thống nhất lại phạm vi quantize, framing và state trước khi dùng bản int8.
- Samplewise float normalization không áp dụng cho hai đầu ra này; các trường cấu hình vẫn được ghi.

## Bàn giao

Export chuẩn hóa hiện hành chứa:

- `X_normalized_float32.npy`: `[N,T,F]`, tensor feature duy nhất khi mọi WAV cùng shape.
- `y.npy`: int32, thứ tự khớp dòng manifest và trục N của X.
- `classes.yaml`, `label_map.json`: giữ nguyên thứ tự/nhãn cũ, kể cả nhãn chưa có mẫu.
- `manifest.jsonl`, `manifest.csv`: source path, label/id, chỉ số hàng trong X,
  SHA256 WAV/PCM, shape, duration, RMS, peak, DC, clipping, duplicate group và flags.
- `checksums.json` chứa SHA256 của tensor X gộp và các file package; không cần
  thêm SHA/file `.npy` riêng cho từng mẫu.
- `frontend_config.json`, `sources.sha256`, `dataset_report.json`, `rejected.json`, `checksums.json`.
- `features/` chỉ được tạo làm fallback khi các mẫu có shape khác nhau; khi đó
  mỗi mẫu có file riêng thay cho tensor X gộp.
- `tool/`: executable portable và mã adapter/CLI/orchestrator; build từ source cần SDK/project config gốc.

Giữ nhãn folder; không suy ra nhãn từ model on/off và không tự sửa nhãn dựa trên RMS.
Không bỏ file chỉ vì clipping hoặc ít năng lượng; flags giúp người thu âm kiểm tra.
Duplicate PCM được giữ và có cùng `group_id`; không nên đặt cùng nội dung vào train/test khác nhau.
Speaker/session chưa có metadata nên để null, không bịa split. Chưa kiểm tra ngữ nghĩa nhãn bằng nghe.

Các nhãn thiếu trong báo cáo là trạng thái thu âm hiện thời, không phải lỗi của extractor.
Không thể gọi dataset đủ tất cả lớp cho tới khi thu đủ dữ liệu; công cụ có thể dùng ngay để xuất lại.
