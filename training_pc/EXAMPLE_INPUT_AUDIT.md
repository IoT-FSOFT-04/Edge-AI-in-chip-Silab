# Kiểu dữ liệu đầu vào example và quy ước training

> Cập nhật 30/11/2026: nội dung dưới đây là kiểm tra **baseline int8 cũ**.
> Theo yêu cầu bổ sung normalization, hợp đồng training hiện hành đã chuyển sang
> `X_normalized_float32.npy`, chuẩn hóa mean/std từ spectrogram uint16 trước
> quantization. Xem `training_input_contract.json` và README bộ normalized mới.
> Scale=1/zero-point=0 dưới đây chỉ mô tả model example cũ, không ràng buộc model mới.

Ngày kiểm tra: 29/11/2026. Đã đọc source project, source AIML 3.0.2 cài trên máy,
FlatBuffer TFLite gốc và FlatBuffer nhúng trong header được sinh từ model.
Không suy luận kiểu đầu vào từ kiểu đầu ra hoặc tên model.

## Kết luận đã xác nhận

**Đầu vào model KWS của example là INT8.** Feature uint16 chỉ là đầu ra trung gian
của DSP. Model KWS không nhận trực tiếp PCM int16 và không nhận feature uint16.

| Vị trí kiểm tra | Kết quả |
|---|---|
| `firmware/voice_control_light.cc:139` | Gọi `sl_ml_audio_feature_generation_fill_tensor(input_tensor(0))` trước inference |
| AIML `feature_generator/audio/src/sl_fe_audio.c:258` | Hàm fill chỉ chấp nhận `kTfLiteInt8`; kiểu khác trả INVALID_PARAMETER |
| Cùng file, nhánh dynamic scale | Gọi `sli_ml_audio_feature_generation_get_features_dynamically_quantized` và ghi vào `input_tensor->data.int8` |
| `firmware/autogen/keyword_spotting_on_off_v2_generated_parameters.h:75` | Dynamic quantization bật, range 40 dB, cửa sổ 1000 ms |
| `firmware/config/sl_fe_audio_keyword_spotting_on_off_v2_config.h:128` | Gain thực tế của instance là 1 |
| Model gốc `keyword_spotting_on_off_v2.tflite` | Input INT8, shape [1,99,68,1], scale 1.0, zero-point 0 |
| Model được nhúng trong `keyword_spotting_on_off_v2_generated.hpp` | Input INT8, shape [1,99,68,1], scale 1.0, zero-point 0 |

Tên tensor input gốc: `serving_default_conv2d_input:0`.
Model example có ba lớp `on, off, _unknown_`; model mới cần tám lớp của dự án.
Thông tin input scale/zero-point ở trên **không phải** output scale/zero-point.
Model gốc và model đã codegen có hash khác nhau, nhưng hợp đồng input giống nhau.
Hash cả hai được lưu trong `config/training_input_contract.json`.

Project hiện mặc định build Recorder-only trong CMake và không chạy inference.
Kết luận INT8 áp dụng cho nhánh KWS của example được giữ lại, không có nghĩa
firmware Recorder đã chạy model này hoặc model tám nhãn mới.

## Chốt kiểu dữ liệu cho người training

- File feature chính: **`X_int8.npy`** hoặc `features_int8/<LABEL>/*.npy`.
- Đưa vào mô hình khi training bằng **float32 giữ nguyên giá trị −128…127**:
  `X_train = X_int8.astype(np.float32)`.
- Nếu model cần trục kênh ảnh: `X_train = X_train[..., None]`.
- Không chia 128, 255 hoặc 32768; không cộng 128; không standardize/rescale
  thêm bên ngoài model. Không dùng `uint16` làm đầu vào train của quy ước này.
- MCU nhận INT8 trực tiếp từ quantizer SDK, không lượng tử hóa lại feature lần nữa.

Lý do không mâu thuẫn giữa float32 lúc training và int8 lúc inference:
`x_real = input_scale × (q_int8 - input_zero_point)`.
Với scale=1 và zero-point=0 đã đọc từ model, `x_real=q_int8`.
Ví dụ q=-80 được đưa vào training dưới dạng float32 -80.0; MCU nhận byte int8 -80.
Đổi dtype ở đây không đổi miền giá trị hoặc thông tin feature.

Không có training script gốc của example trong phần đã kiểm tra. Cách chuẩn bị
float32 trên được xác định từ hợp đồng tensor đã kiểm chứng; không khẳng định
đã khôi phục nguyên vẹn quá trình training ban đầu của Silicon Labs.

Khi người training xuất model sau này, **không được chỉ nhìn dtype INT8 rồi kết
luận đã khớp**. Phải kiểm tra input scale=1, zero-point=0, shape, thứ tự nhãn và
toàn bộ preprocessing. SDK fill_tensor hiện ghi q trực tiếp và không dùng
`input_tensor->params.scale/zero_point` để đổi lại miền giá trị.
Nếu model mới có scale/zero-point khác, phải điều chỉnh quy trình tạo model hoặc
thiết kế mapping rõ ràng trước khi triển khai. Lần này chưa quantize/convert model.

## Thuật toán chuyển feature uint16 sang int8

Giữ nguyên `sli_fe_audio_dynamic_quantize_i8` từ SDK:

1. Range nguyên từ 40 dB và log shift 6:
   `R = int(40 × 2^6 × ln(10)/20) = 294`.
2. Lấy `max_value` trên **toàn cửa sổ feature đầu vào model**.
3. `min_value = max(max_value - R, 0)`.
4. `value_range = max(max_value - min_value, 1)`.
5. `q = clamp(((feature - min_value) × 255) / value_range - 128, -128, 127)`,
   dùng phép chia số nguyên đúng như mã C của SDK.

Đây là mô tả để đối chiếu; extractor PC gọi source SDK, không triển khai lại
quantizer bằng Python. Trường hợp feature toàn 0 cho q toàn -128.

## Cửa sổ thời gian đã chốt: 2 giây

Example: 1000 ms, 99×68, shape tensor [1,99,68,1], INT8.
Bộ dữ liệu đã tạo: 2000 ms, 199×68, shape batch [N,199,68,1], INT8.
Hai bên hiện cùng DSP và cách mã hóa, nhưng **chưa cùng kích thước cửa sổ**.

Người dùng đã chọn **2000 ms**. Giữ trọn WAV và feature int8 hiện có;
không cần trích xuất lại vì mỗi mẫu đã có 199 × 68 phần tử.
Training dùng float32 giữ nguyên giá trị int8, shape `[N, 199, 68, 1]`.
Dynamic quantization 40 dB áp dụng trên toàn bộ cửa sổ 199 frame.

Khi tích hợp model mới, input phải là INT8 `[1, 199, 68, 1]`, scale=1,
zero-point=0 và metadata frontend phải đặt `sample_length_ms=2000`.
Model example 99 frame và firmware hiện tại chưa được sửa trong bước này.
Trường `firmware_sample_length_ms=1000` trong `frontend_config.json` giữ lại
nguồn gốc cấu hình; thời lượng đã chọn nằm trong `training_input_contract.json`.

## Trạng thái DSP cần đối chiếu trước khi triển khai

Example cập nhật frontend liên tục, giữ trạng thái DC notch/noise reduction và
đưa cửa sổ feature gần nhất vào model. Dataset PC reset frontend ở đầu mỗi WAV.
Nếu cùng PCM nhưng lịch sử trước cửa sổ khác nhau, feature có thể khác.

Vì vậy, cùng int8 và cùng window chưa tự chứng minh bit-exact. Khi tích hợp model,
cần chốt chính sách streaming/reset, kiểm tra warm-up và đối chiếu cùng luồng PCM
trên PC/MCU. Chưa có xác nhận bit-exact về trạng thái này hoặc về CMSIS scalar
so với ARM DSP. Không thay đổi Recorder để thử nghiệm trong bước chốt dtype.
