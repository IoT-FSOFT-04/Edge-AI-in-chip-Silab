# Python GUI & BLE Client — EFR32 VoiceLED

Ứng dụng desktop Python điều khiển và đồng bộ trạng thái đèn LED0 với kit **EFR32MG26 (BRD2608A)** qua Bluetooth Low Energy (`bleak`).

## Cài đặt

Từ thư mục gốc repository (Windows PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r gui\requirements.txt
```

## Chạy ứng dụng

```powershell
.\.venv\Scripts\python.exe -m gui.app
```

- **BLE thật:** Bật Bluetooth trên Windows, cấp nguồn/flash firmware lên kit BRD2608A, bấm **Quét BLE** → chọn `EFR32 VoiceLED` → bấm **Kết nối**.
- **Mock Mode:** Chọn tab **Mock Mode** trên thanh đầu để test toàn bộ giao diện (bật/tắt, độ sáng, hẹn giờ đếm ngược, giả lập AI `YES`/`NO`, rớt kết nối) mà không cần phần cứng.

## Hợp đồng GATT BLE áp dụng

Khớp trực tiếp với `firmware/ble_led_service.c` và `firmware/config/btconf/gatt_configuration.btconf`:

- **Device Name:** `EFR32 VoiceLED`
- **Service UUID:** `a1b2c3d4-e5f6-4789-9012-3456789abc00`
- **LED State (`...abc01`):** Read / Write / Notify — `1 byte uint8` (`0x00` OFF, `0x01` ON)
- **LED Brightness (`...abc02`):** Read / Write / Notify — `1 byte uint8` (`0..100`%)
- **LED Timer (`...abc03`):** Read / Write — `5 bytes <BI` (`action`: `0` hủy, `1` hẹn BẬT, `2` hẹn TẮT; `seconds`: `1..86400`)
- **AI Result (`...abc04`, tùy chọn):** Nếu firmware bổ sung characteristic này, GUI tự động bật Notify; nếu chưa có, GUI tự suy luận tạm từ `LED State` Notify không xuất phát từ GUI/Timer.

## Chạy kiểm thử tự động

```powershell
.\.venv\Scripts\python.exe -m pytest gui\tests
```
