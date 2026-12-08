# Firmware Silicon Labs

Firmware trong thư mục này dành cho **EFR32MG26 / BRD2608A**, sử dụng Simplicity SDK và MicriumOS.

## Các project

- [Recorder](recorder/README.md): project SLC độc lập để thu PCM qua microphone và gửi dữ liệu về PC bằng VCOM. Cấu hình runtime, định dạng PCM và cách build được mô tả trong README của Recorder.
- [Project suy luận](aiml_soc_voice_control_light_blink_concurrent_efr32_micriumos.slcp): project gốc là của example nhận diện lệnh mẫu `on`/`off` và điều khiển LED.

## Cấu hình firmware

- [config/](config/): cấu hình microphone, VCOM và giới hạn capture.
- [autogen/](autogen/): mã do SLC/Simplicity Studio tạo; không chỉnh sửa trực tiếp.
- [cmake_gcc/](cmake_gcc/): cấu hình build GCC/CMake; mặc định build Recorder với `BUILD_RECORDER_ONLY=ON`.
