# Firmware Recorder thu dữ liệu KWS độc lập

Dự án SLC này tạo trình ghi PCM tạm thời cho BRD2608A / EFR32MG26. Dự án được giữ tách biệt với project suy luận trong thư mục `firmware/`; project gốc và mã nguồn suy luận vẫn được giữ nguyên.

## Mục tiêu runtime

- Firmware khởi động ở `IDLE_MODE`, không tự động thu âm.
- PC chọn class và thời lượng, rồi gửi `RECORD_START` qua VCOM.
- Task MicriumOS chuyển sang `RECORDING_MODE`, thu PCM qua API `sl_mic_*` của SDK, rồi chuyển sang `RECORDING_TRANSFER_MODE`.
- PCM được truyền theo packet có sequence number, CRC-32 và ACK/NACK.
- Khi truyền xong, firmware trở lại `IDLE_MODE`; example model `on`/`off`, inference và điều khiển LED không được khởi chạy.

## Cấu hình và giới hạn thu âm

- PCM 16 kHz, mono, signed 16-bit little-endian; sample rate lấy từ metadata hiện được cấu hình cho frontend.
- Thời lượng thu 100–5000 ms; buffer chứa tối đa 160,000 byte PCM.
- VCOM dùng EUSART0 ở 115200 baud.
- Buffer capture tĩnh được cấp trước. Callback DMA chỉ copy chunk, không ghi VCOM. Dữ liệu được truyền bằng ACK/NACK và CRC sau khi microphone đã dừng.
- Project giữ các component `mic_driver`, `mic_i2s_driver`, DMA, board và VCOM hiện có. Không tự triển khai driver I2S/DMA hoặc thay đổi pin/clock microphone.
- Audio Feature Generator không được khởi tạo trong Recorder để tránh tranh quyền microphone hoặc DMA với Recording Mode. Source component vẫn nằm trong project để có thể phát triển KWS về sau.

Chi tiết về GUI, protocol và cách sử dụng được trình bày trong [hướng dẫn thu âm](../../training_pc/tools/audio_capture/README.md).

## Project và các file chính

- [dataset_recorder.slcp](dataset_recorder.slcp): cấu hình project Recorder và các SDK component được phân giải.
- [app_recorder.c](app_recorder.c): điểm vào của ứng dụng Recorder.
- [audio_capture_service.cc](../audio_capture_service.cc): task Recorder, state machine, callback copy PCM và giao thức VCOM.
- [audio_capture_config.h](../config/audio_capture_config.h): cấu hình chế độ thu và định dạng PCM.
- [cmake_gcc/CMakePresets.json](cmake_gcc/CMakePresets.json): cấu hình build GCC/CMake; dùng preset `default_config`.
- Project Recorder chỉ bao gồm entry point, audio capture service dùng chung, cấu hình microphone/VCOM và các SDK component được khai báo qua `dataset_recorder.slcp`. Nó sử dụng các component hiện có `mic_driver`, `mic_i2s_driver`, MicriumOS và VCOM.
