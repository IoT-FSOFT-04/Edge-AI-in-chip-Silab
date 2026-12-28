# Edge AI Voice + BLE LED Control Firmware

**[YES/NO + BLE xG26 - firmware, model, Python GUI](yes-no/README.md)** | Windows: `yes-no\RUN_YES_NO.cmd`

## Build ON/OFF (Simplicity Studio)

Repository này phát triển firmware Silicon Labs cho **EFR32MG26 / BRD2608A**, sử dụng Simplicity SDK `2026.6.2` và MicriumOS, kết hợp nhận diện từ khóa AI (`on`/`off`) và điều khiển đèn LED qua Bluetooth Low Energy (BLE) cho Python GUI.

```text
BRD2608A Microphone (I2S/DMA)
  -> Silicon Labs Audio Frontend
  -> KWS Model (voice_control_light.cc) ─┐
                                           ├──> led_control (OS_MUTEX + sl_pwm_led0) <──> ble_led_service (GATT + Sleep Timer)
                                           └──────────────────────────────────────────(Notify via external_signal)──> Python GUI (BLE)
```

## Kiến trúc các module chính

- [firmware/voice_control_light.cc](firmware/voice_control_light.cc): Đã tối giản bằng cách loại bỏ model blink/sinwave (`sinwave_step()`, `sl_ml_blink_model_handle`); giữ nguyên luồng thu âm và nhận diện từ khóa `on`/`off` trong `process_output()` để nhóm thay model mới vào sau.
- [firmware/led_control.c](firmware/led_control.c) & [firmware/led_control.h](firmware/led_control.h): Module dùng chung quản lý độc quyền `sl_pwm_led0`, lưu trạng thái bật/tắt và độ sáng (`0–100%`), đồng bộ an toàn giữa AI và BLE qua MicriumOS Mutex (`led_mutex`).
- [firmware/ble_led_service.c](firmware/ble_led_service.c) & [firmware/ble_led_service.h](firmware/ble_led_service.h): Triển khai `sl_bt_on_event()`, quảng bá với tên `EFR32 VoiceLED`, xử lý GATT User Read/Write/Notify và hẹn giờ bật/tắt không chặn bằng `sl_sleeptimer` + `sl_bt_external_signal()`.
- [firmware/config/btconf/gatt_configuration.btconf](firmware/config/btconf/gatt_configuration.btconf): Định nghĩa `LED Control Service` (`a1b2c3d4-e5f6-4789-9012-3456789abc00`) gồm 3 characteristic (`Value Settings = User`):
  - `LED State` (`...abc01`): Read / Write / Notify (1 byte: `0x00` OFF, `0x01` ON).
  - `LED Brightness` (`...abc02`): Read / Write / Notify (1 byte: `0..100`%).
  - `LED Timer` (`...abc03`): Read / Write (5 bytes little-endian: `[action: 1B][seconds: 4B uint32]`).
- [firmware/app.c](firmware/app.c): Khởi tạo theo thứ tự `led_init()` → `ble_led_service_init()` → `voice_control_light_init()`.

## Tài liệu và build

- **Tài liệu đồng bộ AI - BLE - Python GUI (PDF):** [output/pdf/AI_BLE_GUI_Sync_Spec.pdf](output/pdf/AI_BLE_GUI_Sync_Spec.pdf)
- Xem [AGENTS.md](AGENTS.md), [firmware/AGENTS.md](firmware/AGENTS.md) và [.github/instructions/firmware.instructions.md](.github/instructions/firmware.instructions.md) để biết quy tắc phát triển.
- Tài liệu tham khảo MicriumOS, Embedded C và sơ đồ hệ thống nằm trong [firmware/tailieu/](firmware/tailieu/).
- Xem [firmware/readme.md](firmware/readme.md) để biết cấu trúc build CMake GCC (`firmware/cmake_gcc/`) và lưu ý `slc generate`.

Khi thay model KWS mới, cần đối chiếu metadata triển khai (tensor, dtype, quantization, frontend, nhãn và ngân sách RAM) trước khi tích hợp. Build thành công không thay thế xác minh trên board.

## Trạng thái

- Đã tối giản pipeline AI (`voice_control_light.cc`), tách `led_control`, cấu hình GATT (`gatt_configuration.btconf`), tích hợp `ble_led_service`, tái sinh qua `slc generate` và build CMake GCC thành công (`aiml_soc_voice_control_light_blink_concurrent_efr32_micriumos.out`).
- **Chưa kiểm chứng trên phần cứng thực tế:** chưa flash lên board BRD2608A để test thu âm/inference thực tế, quảng bá/kết nối BLE với Python GUI, Notify, PWM LED0 và đếm ngược Timer.
