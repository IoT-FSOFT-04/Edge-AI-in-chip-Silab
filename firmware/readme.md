# Firmware Silicon Labs

Firmware trong thư mục này dành cho **EFR32MG26 / BRD2608A**, sử dụng Simplicity SDK và MicriumOS.

## Project hiện tại

- [Project inference](aiml_soc_voice_control_light_blink_concurrent_efr32_micriumos.slcp):
  example nhận diện lệnh `on`/`off` và điều khiển LED bằng blink model.
- CMake GCC trong [cmake_gcc/](cmake_gcc/) build project inference này theo cấu hình gốc.

Pipeline thu âm Recorder và các công cụ training trên PC đã được gỡ khỏi repository.
Model KWS được cung cấp sẵn sẽ được tích hợp vào firmware sau khi xác minh metadata triển khai:
input/output tensor, dtype, quantization, frontend, nhãn và ngân sách RAM.

Mã trong [autogen/](autogen/) do SLC/Simplicity Studio tạo; không chỉnh sửa trực tiếp.
Build và kiểm thử trên PC không xác nhận inference hoạt động trên board.
