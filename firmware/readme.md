# Silicon Labs firmware

Firmware recorder cho **EFR32MG26 / BRD2608A**, dùng Simplicity SDK, MicriumOS,
microphone I2S và VCOM.

## Mục tiêu runtime

- Firmware khởi động trong `IDLE_MODE`, không tự động thu âm.
- PC chọn class và thời lượng, rồi gửi `RECORD_START` qua VCOM.
- MicriumOS task chuyển sang `RECORDING_MODE`, thu PCM qua API `sl_mic_*` của
  SDK, rồi chuyển sang `RECORDING_TRANSFER_MODE`.
- PCM được truyền theo packet có sequence number, CRC-32 và ACK/NACK.
- Kết thúc truyền, firmware trở lại `IDLE_MODE`; example model `on`/`off`,
  inference và điều khiển LED không được khởi chạy.

Project giữ nguyên component `mic_driver`, `mic_i2s_driver`, DMA, board và VCOM.
Không tự triển khai driver I2S/DMA hoặc thay đổi pin/clock microphone. Audio
Feature Generator không được khởi tạo trong recorder; do đó không tranh quyền
microphone hoặc DMA với Recording Mode. Source component vẫn có trong project
cho khả năng phát triển KWS về sau.

Component và cấu hình project nằm trong
  [aiml_soc_voice_control_light_blink_concurrent_efr32_micriumos.slcp](aiml_soc_voice_control_light_blink_concurrent_efr32_micriumos.slcp).

## Cấu hình thu âm

- 16 kHz, mono, signed PCM 16-bit little-endian; lấy sample rate từ metadata
  hiện đang cấu hình cho frontend.
- Thời lượng 100–5000 ms, tối đa 160,000 byte PCM trong buffer.
- VCOM EUSART0, 115200 baud.
- Buffer capture tĩnh được cấp trước; callback DMA chỉ copy chunk, không ghi
  VCOM. Truyền dữ liệu có ACK/NACK và CRC sau khi microphone đã dừng.
- Chi tiết GUI, protocol và cách dùng ở
  [audio capture guide](../training_pc/tools/audio_capture/README.md).

## Các file chính

- [audio_capture_service.cc](audio_capture_service.cc): task recorder, state
  machine, callback sao chép PCM và giao thức VCOM.
- [recorder/](recorder/): project SLC tối giản (`dataset_recorder.slcp`) và
  `app_recorder.c` tách biệt hoàn toàn khỏi pipeline inference.
- [voice_control_light.cc](voice_control_light.cc): source inference demo gốc
  được giữ nguyên (không liên kết vào build Recorder mặc định).
- [config/](config/): cấu hình microphone, VCOM và giới hạn capture.
- [autogen/](autogen/): mã được SLC/Simplicity Studio sinh tự động; không sửa
  trực tiếp.
- [audio_capture_config.h](config/audio_capture_config.h): cấu hình chế độ thu
  và định dạng PCM.
- [cmake_gcc/](cmake_gcc/): cấu hình build GCC/CMake (mặc định build Recorder
  với `BUILD_RECORDER_ONLY=ON`).
