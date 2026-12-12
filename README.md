# Edge AI Keyword Spotting Firmware

Repository này hiện tập trung vào firmware Silicon Labs cho **EFR32MG26 / BRD2608A**,
sử dụng Simplicity SDK và MicriumOS.

```text
BRD2608A microphone
  -> Silicon Labs audio frontend
  -> KWS model được cung cấp để tích hợp
  -> xử lý lệnh và điều khiển LED
```

Model sẽ được cung cấp sẵn; repository không còn chứa pipeline thu dữ liệu trên PC,
training hoặc export model. Firmware hiện có project demo nhận diện lệnh `on`/`off`
và blink LED. Model KWS được cung cấp chưa được xác nhận là đã tích hợp vào demo hoặc
chạy trên board.

## Tài liệu và build

- Xem [AGENTS.md](AGENTS.md), [firmware/AGENTS.md](firmware/AGENTS.md) và
  [.github/instructions/firmware.instructions.md](.github/instructions/firmware.instructions.md)
  để biết quy tắc và workflow.
- Tài liệu tham khảo PDF và HTML nằm trong [firmware/tailieu/](firmware/tailieu/), gồm manual
  MicriumOS, sơ đồ hệ thống và tài liệu AI/ML.
- Xem [firmware/readme.md](firmware/readme.md) để biết project inference và cấu hình build.
- CMake GCC trong `firmware/cmake_gcc/` build project firmware gốc; không còn target Recorder.

Khi nhận model, cần đối chiếu metadata triển khai (tensor, dtype, quantization, frontend,
nhãn và ngân sách RAM) trước khi tích hợp. Build thành công không thay thế xác minh trên board.

## Trạng thái

Firmware source hiện có demo model `on`/`off` và blink. Model KWS sẽ được cung cấp để tích hợp;
chưa xác nhận tích hợp hoặc inference trên phần cứng.
