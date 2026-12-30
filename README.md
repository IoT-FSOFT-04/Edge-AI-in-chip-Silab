# Edge AI Voice (YES/NO) + BLE LED Control Firmware

Repository phát triển hệ thống **Edge AI + Bluetooth Low Energy (BLE)** trên kit **Silicon Labs EFR32MG26 / BRD2608A**, sử dụng **Simplicity SDK `2026.6.2`**, **AI/ML Extension `3.0.2` (MVPv1)** và **MicriumOS**, kết hợp nhận diện giọng nói **`YES` / `NO`** đồng bộ hai chiều với **Python BLE GUI**.

```text
BRD2608A Microphone (I2S/DMA 16 kHz)
  -> TFLM Microfrontend (49x40 INT8)
  -> Google Micro Speech YES/NO (MVPv1 ~13.3 ms, voice_control_light.cc) ─┐
                                                                           ├──> led_control (OS_MUTEX + sl_pwm_led0) <──> ble_led_service (GATT + Sleep Timer)
                                                                           └──────────────────────────────────────────(Notify via external_signal)──> Python GUI (gui.app)
```

## Kiến trúc các module chính

- [firmware/voice_control_light.cc](firmware/voice_control_light.cc) & [firmware/voice_led.h](firmware/voice_led.h): Đã loại bỏ hoàn toàn các model `on/off` và `blink` cũ; chạy mô hình [micro_speech_quantized.tflite](firmware/config/tflite/micro_speech_quantized.tflite) (*Google Micro Speech INT8, 18,800 bytes, nhãn `silence, unknown, yes, no`*) được biên dịch cho bộ tăng tốc phần cứng **MVPv1** của `EFR32MG26`, điều khiển bật/tắt đèn qua `apply_voice_command()` $\rightarrow$ `led_set_state()`.
- [firmware/led_control.c](firmware/led_control.c) & [firmware/led_control.h](firmware/led_control.h): Module dùng chung quản lý độc quyền PWM `sl_pwm_led0`, lưu trạng thái bật/tắt và độ sáng (`0–100%`), đồng bộ an toàn giữa Task AI và Task BLE qua MicriumOS Mutex (`led_mutex`).
- [firmware/ble_led_service.c](firmware/ble_led_service.c) & [firmware/ble_led_service.h](firmware/ble_led_service.h): Triển khai `sl_bt_on_event()`, quảng bá BLE với tên `EFR32 VoiceLED`, xử lý GATT User Read/Write/Notify và hẹn giờ bật/tắt không chặn bằng `sl_sleeptimer` + `sl_bt_external_signal()`.
- [firmware/config/btconf/gatt_configuration.btconf](firmware/config/btconf/gatt_configuration.btconf): Định nghĩa `LED Control Service` (`a1b2c3d4-e5f6-4789-9012-3456789abc00`) gồm 3 characteristic (`Value Settings = User`):
  - `LED State` (`...abc01`): Read / Write / Notify (1 byte: `0x00` OFF, `0x01` ON).
  - `LED Brightness` (`...abc02`): Read / Write / Notify (1 byte: `0..100`%).
  - `LED Timer` (`...abc03`): Read / Write (5 bytes little-endian: `[action: 1B][seconds: 4B uint32]`).
- [firmware/app.c](firmware/app.c): Khởi tạo theo thứ tự `led_init()` $\rightarrow$ `ble_led_service_init()` $\rightarrow$ `voice_control_light_init()`.
- [gui/app.py](gui/app.py) & [gui/ble_client.py](gui/ble_client.py): Giao diện điều khiển Python trên Windows qua thư viện `Bleak` (bỏ qua GATT cache cũ của Windows WinRT để khám phá trực tiếp `LED Control Service`).
- [yes-no/README.md](yes-no/README.md): Kịch bản tiện ích chạy nhanh (`yes-no\RUN_YES_NO.cmd`) và bản build đối chiếu trên CPU CMSIS-NN.

## Hướng dẫn Build, Nạp & Chạy Python GUI

1. **Build & Nạp firmware (`firmware/`):**
   - Mở thư mục `firmware/` trong **Simplicity Studio v6** hoặc **VS Code Silicon Labs Extension** để bấm trực tiếp nút **Build** / **Flash**; hoặc build bằng CMake GCC theo preset `project` / `default_config` trong [firmware/cmake_gcc/](firmware/cmake_gcc/).
2. **Chạy giao diện Python BLE GUI:**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r gui\requirements.txt
   .\.venv\Scripts\python.exe -m gui.app
   ```
   Bấm **Quét BLE** $\rightarrow$ chọn **`EFR32 VoiceLED`** (`EFR32 Vo`) $\rightarrow$ bấm **Kết nối**.

## Hồ sơ tài liệu dự án

- **Đặc tả đồng bộ AI – BLE – Python GUI (PDF):** [output/pdf/AI_BLE_GUI_Sync_Spec.pdf](output/pdf/AI_BLE_GUI_Sync_Spec.pdf)
- **Sổ tay học tập BLE & MicriumOS trên EFR32:** [output/So_Tay_Hoc_Tap_BLE_MicriumOS_EFR32.md](output/So_Tay_Hoc_Tap_BLE_MicriumOS_EFR32.md)
- **Sơ đồ kịch bản tương tác tiếng Việt (PNG):** [output/scenarios/](output/scenarios/)
- **Sơ đồ kiến trúc code, task & timing (SVG/MD):** [output/firmware_runtime_diagrams.md](output/firmware_runtime_diagrams.md)
- **Tài liệu kỹ thuật gốc (Sơ đồ hệ thống, MicriumOS, Embedded C):** [firmware/tailieu/](firmware/tailieu/)
- **Quy tắc phát triển cho Agent & nhóm:** [AGENTS.md](AGENTS.md), [firmware/AGENTS.md](firmware/AGENTS.md), [.github/instructions/firmware.instructions.md](.github/instructions/firmware.instructions.md)

## Trạng thái hiện tại

- Đã thay thế hoàn toàn model `on/off` + `blink` cũ trong `firmware/` bằng `Google Micro Speech YES/NO` chạy trên phần cứng **MVPv1** (~`13.27 ms` / lần suy luận, `drops=0`).
- Đã build, nạp lên mạch **`BRD2608A` (`EFR32MG26B510F3200IM68`)** thật và kiểm chứng kết nối GATT Read/Write/Notify hai chiều với giao diện Python GUI trên Windows.
