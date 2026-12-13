# Firmware Silicon Labs

Firmware trong thư mục này dành cho **EFR32MG26 / BRD2608A**, sử dụng Simplicity SDK `2026.6.2` và MicriumOS.

## Project hiện tại

- [aiml_soc_voice_control_light_blink_concurrent_efr32_micriumos.slcp](aiml_soc_voice_control_light_blink_concurrent_efr32_micriumos.slcp):
  project kết hợp nhận diện giọng nói AI (`voice_control_light.cc`, đã bỏ blink/sinwave model) và điều khiển LED0 qua BLE (`ble_led_service.c` + [gatt_configuration.btconf](config/btconf/gatt_configuration.btconf)).
- [led_control.c](led_control.c) / [led_control.h](led_control.h): module dùng chung quản lý độc quyền PWM `sl_pwm_led0`, trạng thái bật/tắt và độ sáng `0–100%` (bảo vệ bằng MicriumOS Mutex).
- [app.c](app.c): gọi `led_init()`, `ble_led_service_init()` và `voice_control_light_init()` trong `app_init()`.
- CMake GCC trong [cmake_gcc/](cmake_gcc/) build firmware theo preset `project` (configure) và `default_config` (build).

## Lưu ý bảo trì & sinh mã

- Khi thay đổi `.slcp` hoặc [gatt_configuration.btconf](config/btconf/gatt_configuration.btconf), hãy chạy `slc generate` để cập nhật lại [autogen/](autogen/) và cấu hình CMake; không sửa trực tiếp các file trong [autogen/](autogen/).
- Khi thay model KWS mới vào [voice_control_light.cc](voice_control_light.cc), cần đối chiếu input/output tensor, dtype, quantization, frontend, nhãn và ngân sách RAM, đồng thời giữ nguyên lời gọi `led_get_state()` / `led_set_state()` để đồng bộ với BLE.
- Tài liệu đồng bộ cho cả nhóm: [AI_BLE_GUI_Sync_Spec.pdf](../output/pdf/AI_BLE_GUI_Sync_Spec.pdf).
- Build thành công trên PC chưa thay thế kiểm chứng thực tế trên board BRD2608A (thu âm, BLE Notify/Read/Write, PWM, Sleep Timer).
