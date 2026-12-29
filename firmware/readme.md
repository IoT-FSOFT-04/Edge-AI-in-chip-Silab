# Firmware Silicon Labs (YES/NO + BLE)

Firmware trong thư mục này dành cho **EFR32MG26B510F3200IM68 / BRD2608A**, sử dụng **Simplicity SDK `2026.6.2`**, **AI/ML Extension `3.0.2`** và **MicriumOS**.

## Cấu trúc các thành phần chính

- [aiml_soc_voice_control_light_blink_concurrent_efr32_micriumos.slcp](aiml_soc_voice_control_light_blink_concurrent_efr32_micriumos.slcp):
  cấu hình project chính tích hợp model nhận diện từ khóa **`YES` / `NO`** ([config/tflite/micro_speech_quantized.tflite](config/tflite/micro_speech_quantized.tflite) + [config/tflite/micro_speech_quantized.mlconf](config/tflite/micro_speech_quantized.mlconf)) biên dịch cho bộ tăng tốc phần cứng **MVPv1** cùng cấu hình Bluetooth GATT ([config/btconf/gatt_configuration.btconf](config/btconf/gatt_configuration.btconf)).
- [voice_control_light.cc](voice_control_light.cc) & [voice_led.h](voice_led.h): thu âm I2S/DMA `16 kHz`, trích xuất đặc trưng `49×40` INT8, chạy `sl_ml_model_run()` trên MVPv1 (~`13.3 ms`) và đồng bộ đèn qua `apply_voice_command()`.
- [led_control.c](led_control.c) / [led_control.h](led_control.h): module dùng chung quản lý độc quyền PWM `sl_pwm_led0`, trạng thái bật/tắt và độ sáng `0–100%` (bảo vệ bằng MicriumOS `OS_MUTEX`).
- [ble_led_service.c](ble_led_service.c) / [ble_led_service.h](ble_led_service.h): quản lý quảng bá `EFR32 VoiceLED`, GATT Read/Write/Notify và hẹn giờ không chặn bằng `sl_sleeptimer` + `sl_bt_external_signal()`.
- [app.c](app.c): gọi `led_init()`, `ble_led_service_init()` và `voice_control_light_init()` trong `app_init()`.
- [cmake_gcc/](cmake_gcc/): cấu hình CMake GCC theo preset `project` (configure) và `default_config` (build).

## Lưu ý bảo trì & sinh mã

- Khi thay đổi `.slcp`, `.mlconf` hoặc [gatt_configuration.btconf](config/btconf/gatt_configuration.btconf), hãy chạy `slc generate` (hoặc lưu trong Simplicity Studio v6) để cập nhật lại [autogen/](autogen/) và cấu hình CMake; không sửa trực tiếp các file trong [autogen/](autogen/).
- Tài liệu đồng bộ chi tiết: [AI_BLE_GUI_Sync_Spec.pdf](../output/pdf/AI_BLE_GUI_Sync_Spec.pdf) và sổ tay học tập [So_Tay_Hoc_Tap_BLE_MicriumOS_EFR32.md](../output/So_Tay_Hoc_Tap_BLE_MicriumOS_EFR32.md).
