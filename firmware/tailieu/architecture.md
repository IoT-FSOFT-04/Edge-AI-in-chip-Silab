# Kiến trúc dự án Edge AI in-chip

Tài liệu này mô tả các phần hiện có trong repository và ranh giới giữa thu âm,
xử lý dữ liệu, model và firmware. Đây là mô tả trạng thái repo, không khẳng định
mọi bước đã được xác nhận trên phần cứng.

## Luồng tổng thể

```text
BRD2608A microphone
  -> firmware recorder (MicriumOS, I2S/DMA)
  -> VCOM packets
  -> training_pc/tools/audio_capture: lưu WAV có nhãn
  -> training_pc/tools/feature_extraction: Silicon Labs audio frontend
  -> features chuẩn hóa -> model Keras / TFLite
  -> tích hợp model và frontend tương thích vào firmware inference
```

Repository có công cụ thu âm/trích feature và artifact model đã xuất; mã huấn
luyện để tái lập model từ đầu hiện chưa có. Đưa model KWS hiện tại vào firmware
chạy thật là bước tích hợp riêng, không được suy ra chỉ từ việc file `.tflite`
đã có trong repo.

## Firmware

`firmware/` chứa hai đường build có mục đích khác nhau:

- `recorder/dataset_recorder.slcp` và `recorder/app_recorder.c` tạo ứng dụng
  recorder; service dùng chung `audio_capture_service.cc` để nhận lệnh qua VCOM,
  thu PCM qua microphone driver của SDK và gửi packet có kiểm tra lỗi.
- `aiml_soc_voice_control_light_blink_concurrent_efr32_micriumos.slcp` là
  project inference demo gốc, với `voice_control_light.cc`,
  `recognize_commands.cc` và model `on/off` cùng model blink.
- CMake GCC ở `firmware/cmake_gcc/` mặc định đặt
  `BUILD_RECORDER_ONLY=ON`; do đó build CMake mặc định là recorder. Đổi sang
  `OFF` chọn danh sách source inference của project demo. Cấu hình `.slcp` và
  lựa chọn CMake là hai thứ cần kiểm tra riêng khi xác định firmware được build.
- `firmware/autogen/` là mã SLC sinh tự động; không sửa trực tiếp. Thay đổi
  component/model phải bắt đầu từ file `.slcp` hoặc cấu hình nguồn phù hợp.

## Training và model trên PC

- `training_pc/tools/audio_capture/` nhận âm thanh và giao thức recorder.
- `training_pc/tools/feature_extraction/` kiểm tra WAV, gọi frontend C/C++ của
  Silicon Labs SDK, chuẩn hóa feature và đóng gói dữ liệu.
- `training_pc/data/processed/` chứa các bộ feature/dataset đã xuất và metadata
  phục vụ kiểm tra, tái lập.
- `training_pc/models/checkpoints/ds_cnn_minh/` hiện có `best.keras`,
  `kws_int8.tflite` và `deployment.json`. Metadata mô tả input `[1,199,68,1]`,
  audio 16 kHz/2 giây, 8 output và tham số quantization.
- `training_pc/config/training_input_contract.json` cùng README là hợp đồng về
  preprocessing; trước khi triển khai cần đối chiếu chúng với metadata model
  nếu giá trị hoặc trạng thái mô tả không thống nhất.
- `training_pc/src/` hiện chưa chứa mã huấn luyện. Vì vậy artifact model có thể
  được dùng/kiểm tra, nhưng training từ đầu chưa tái lập được chỉ từ mã nguồn
  hiện có.

## Ranh giới tích hợp KWS

Model KWS trong `training_pc/models/checkpoints/ds_cnn_minh/` chưa đồng nghĩa
với việc firmware dùng model đó. Firmware inference demo hiện là code riêng;
CMake mặc định không build nó, còn project inference giữ cấu hình/model demo
`on/off`. Frontend hiện tại của example và hợp đồng model KWS mới khác nhau về
thời lượng, tensor shape, nhãn và preprocessing.

Trước khi bật inference KWS trên EFR32 cần đồng bộ tối thiểu:

1. model `.tflite`, input/output type, shape và quantization với metadata;
2. cách tạo feature trên board với pipeline PC, gồm frontend state/reset và
   normalization per-clip;
3. mapping 8 nhãn và cách xử lý lệnh trong ứng dụng;
4. khai báo model/component và nguồn build của đúng target inference;
5. kiểm thử cùng WAV trên PC và board, sau đó xác nhận trên phần cứng.

Không sửa `autogen/` để làm các bước trên. Không tuyên bố parity hoặc hardware
validation nếu chưa chạy phép so sánh tương ứng.

## Quy ước bảo trì

- Đọc `AGENTS.md` và các file trong `.github/instructions/` trước khi sửa.
- Khi sửa firmware cấp thấp, đọc thêm tài liệu tham khảo trong
  `firmware/tailieu/`; hướng dẫn FreeRTOS chỉ áp dụng nếu target thực sự dùng
  FreeRTOS.
- Giữ nguyên WAV nguồn và dataset đã phát hành; exporter hiện yêu cầu output mới.
- Không tự gán ngày, chủ sở hữu task, accuracy hoặc trạng thái xác minh khi thiếu
  bằng chứng.
- README trong từng thư mục con là hướng dẫn thao tác chi tiết; tài liệu này giữ
  vai trò bản đồ kiến trúc cấp repository.
