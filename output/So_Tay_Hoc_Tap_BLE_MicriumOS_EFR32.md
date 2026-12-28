# Sổ tay học tập & ghi chú: BLE + MicriumOS + Edge AI trên EFR32MG26

> **Mục tiêu sổ tay:** Tài liệu học tập và ghi chú cá nhân đi từ con số 0 đến khi nắm chắc toàn bộ kiến trúc BLE, GATT Database, RTOS (MicriumOS), PWM dùng chung và đồng bộ với Python GUI trong dự án `aiml_soc_voice_control_light_blink_concurrent_efr32_micriumos`.
>
> **Board & SDK:** EFR32MG26B510F3200IM68 (BRD2608A) • Simplicity SDK `2026.6.2` • MicriumOS • GCC + CMake

---

## Mục lục & Tiến độ tự học

- [x] **Bài 1:** Hệ thống component `.slcp`, `slc generate` và các file `config/`
- [x] **Bài 2:** Thiết kế GATT Database (`.btconf` → `gatt_db.h` / `gatt_db.c`)
- [ ] **Bài 3:** Chuỗi khởi động chip (`Reset` → `main.c` → `app.c` → MicriumOS Tasks)
- [ ] **Bài 4:** Vòng lặp sự kiện `sl_bt_on_event()` trong `ble_led_service.c`
- [ ] **Bài 5:** Đồng bộ đa luồng (`OS_MUTEX`), `sl_sleeptimer` và cầu nối `sl_bt_external_signal()`
- [ ] **Bài 6:** Kết nối đầu-cuối với Python GUI (`gui/protocol.py` & `bleak`)
- [ ] **Thực hành:** Flash board, xem UART log, test Read/Write/Notify/Timer và giọng nói

---

## Bản đồ tổng thể hệ thống

```mermaid
flowchart LR
    SLCP[".slcp + .btconf (Khai báo component & GATT)"] -->|"slc generate"| AUTOGEN["firmware/autogen/ (gatt_db.c/h, sl_event_handler.c, sl_component_catalog.h)"]
    SLCP -->|"slc generate"| CFG["firmware/config/ (sl_bluetooth_*_config.h, sl_bt_rtos_config_s2.h)"]
    AUTOGEN --> BUILD["CMake + arm-none-eabi-gcc"]
    CFG --> BUILD
    APP["app.c / led_control.c / ble_led_service.c / voice_control_light.cc"] --> BUILD
```

### Luồng tương tác khi chạy trên chip (4 Kịch bản chi tiết)

Toàn bộ quá trình hoạt động thực tế trên chip được tách thành **4 kịch bản độc lập** (đã xuất sẵn thành 4 file ảnh PNG độ phân giải cao trong thư mục `output/scenarios/` kèm sơ đồ Mermaid tiếng Việt có dấu bên dưới):

#### Kịch bản 1: Khởi động hệ thống, Quảng bá & Kết nối BLE với Python GUI
![Kịch bản 1: Khởi động hệ thống, Quảng bá và Kết nối BLE](scenarios/01_khoi_dong_va_ket_noi_ble.png)

```mermaid
sequenceDiagram
    participant Boot as "Khởi động (main.c / app_init)"
    participant AI as "Task AI (Prio 20)"
    participant LED as "led_control (OS_MUTEX + PWM)"
    participant BLE as "Task sự kiện BLE (Prio 50)"
    participant GUI as "Python GUI (Trên PC)"

    Boot->>LED: 1. led_init() — Tạo khóa led_mutex, bật PWM 0% (độ sáng lưu 100%)
    Boot->>BLE: 2. ble_led_service_init() — Đăng ký on_led_changed_callback
    Boot->>AI: 3. voice_control_light_init() — Tạo Task AI thu âm I2S/DMA & nạp model
    Note over BLE: Sự kiện sl_bt_evt_system_boot_id (phần cứng vô tuyến sẵn sàng)
    BLE->>BLE: 4. Tạo bộ quảng bá 100 ms, phát tên "EFR32 VoiceLED" + UUID ...abc00
    GUI->>BLE: 5. Quét thấy thiết bị → Kết nối BLE (connection_opened)
    GUI->>BLE: 6. Ghi 0x0001 vào CCCD (0x2902) bật Notify cho State & Brightness
    BLE->>BLE: 7. Bật cờ state_notify_enabled & brightness_notify_enabled = true
    GUI->>BLE: 8. Đọc đồng bộ trạng thái ban đầu (user_read_request cả 3 đặc tính)
    BLE->>LED: 9. Đọc an toàn led_get_state() & led_get_brightness() qua Mutex
    BLE-->>GUI: 10. Trả về OFF (0x00), Độ sáng 100% (0x64), Timer rảnh (0s)
```

#### Kịch bản 2: Nhận diện giọng nói AI ("on" / "off") & tự động Notify lên Python GUI
![Kịch bản 2: Nhận diện giọng nói AI và tự động Notify lên Python GUI](scenarios/02_giong_noi_ai_dong_bo_gui.png)

```mermaid
sequenceDiagram
    participant AI as "Task AI (Prio 20)"
    participant LED as "led_control (OS_MUTEX + PWM)"
    participant BLE as "Task sự kiện BLE (Prio 50)"
    participant GUI as "Python GUI (Trên PC)"

    AI->>AI: 1. Thu âm 16 kHz I2S/DMA → Trích đặc trưng → Nhận diện từ khóa "on"
    AI->>LED: 2. process_output() gọi led_get_state() kiểm tra trạng thái thật
    LED-->>AI: 3. Trả về false (đèn đang TẮT → cần chuyển sang BẬT)
    AI->>LED: 4. Gọi led_set_state(true)
    Note over LED: 5. Khóa led_mutex → led_state_on = true → Xuất xung PWM → Mở khóa led_mutex
    LED->>BLE: 6. Nhả khóa xong gọi on_led_changed_callback() → sl_bt_external_signal(STATE_NOTIFY)
    Note over BLE: 7. Task BLE thức dậy ở sự kiện sl_bt_evt_system_external_signal_id
    BLE->>LED: 8. Kiểm tra state_notify_enabled == true → gọi led_get_state()
    BLE->>GUI: 9. Gửi GATT Notification (gattdb_led_state = 21, giá trị 0x01)
    GUI->>GUI: 10. Nhận callback Notify → Đổi giao diện sang ĐÈN SÁNG tức thì
```

#### Kịch bản 3: Python GUI chỉnh Độ sáng / Tắt đèn & đồng bộ ngược về Task AI
![Kịch bản 3: Python GUI chỉnh Độ sáng, Tắt đèn và đồng bộ ngược về Task AI](scenarios/03_gui_dieu_khien_den_va_do_sang.png)

```mermaid
sequenceDiagram
    participant AI as "Task AI (Prio 20)"
    participant LED as "led_control (OS_MUTEX + PWM)"
    participant BLE as "Task sự kiện BLE (Prio 50)"
    participant GUI as "Python GUI (Trên PC)"

    GUI->>BLE: 1. Kéo thanh độ sáng 60%: GATT Write [0x3C] vào Handle 24 (Brightness)
    BLE->>LED: 2. Kiểm tra hợp lệ (<= 100) → gọi led_set_brightness(60)
    Note over LED: 3. Khóa Mutex → Lưu độ sáng 60% & cập nhật xung PWM → Mở khóa
    BLE-->>GUI: 4. Gửi phản hồi send_user_write_response(SUCCESS) + Notify 60%
    GUI->>BLE: 5. Bấm nút TẮT đèn: GATT Write [0x00] vào Handle 21 (LED State)
    BLE->>LED: 6. Gọi led_set_state(false) → Khóa Mutex → PWM = 0% → Mở khóa
    BLE-->>GUI: 7. Gửi phản hồi send_user_write_response(SUCCESS) + Notify OFF (0x00)
    Note over AI,LED: Nguồn trạng thái duy nhất: AI không giữ biến cũ riêng lẻ mà hỏi led_control
    AI->>LED: 8. Người dùng nói lại "on" → AI gọi led_get_state() thấy false (biết GUI đã tắt!)
    AI->>LED: 9. AI gọi led_set_state(true) → Đèn sáng lại ở mức 60% mới & Notify lên GUI
```

#### Kịch bản 4: Hẹn giờ Bật/Tắt không chặn bằng Sleep Timer & thoát ngắt ISR an toàn
![Kịch bản 4: Hẹn giờ Bật Tắt không chặn bằng Sleep Timer](scenarios/04_hen_gio_sleeptimer_khong_chan.png)

```mermaid
sequenceDiagram
    participant GUI as "Python GUI (Trên PC)"
    participant BLE as "Task sự kiện BLE (Prio 50)"
    participant TMR as "Sleep Timer (Ngắt phần cứng RTC)"
    participant LED as "led_control (OS_MUTEX + PWM)"
    participant AI as "Task AI (Prio 20)"

    GUI->>BLE: 1. Hẹn TẮT sau 30s: GATT Write 5 bytes <BI [action=0x02, sec=30] vào Handle 27
    BLE->>TMR: 2. configure_led_timer(): Đổi 30s sang tick RTC → sl_sleeptimer_start_timer()
    BLE-->>GUI: 3. Phản hồi ngay send_user_write_response(SUCCESS) (không chặn kết nối)
    Note over GUI,AI: 4. Suốt 30 giây chờ: Task AI vẫn thu âm nhận diện & GUI vẫn đọc số giây còn lại bình thường
    GUI->>BLE: 5. Hỏi thời gian còn lại (GATT Read Handle 27)
    BLE-->>GUI: 6. get_remaining_timer_seconds() trả về [action=0x02, còn 18s]
    Note over TMR: 7. Hết 30 giây → Ngắt RTC gọi on_sleep_timer_expired() trong ngữ cảnh ISR
    TMR->>BLE: 8. Chỉ gọi sl_bt_external_signal(TIMER_EXPIRED) để thoát khỏi ngữ cảnh ngắt
    BLE->>LED: 9. Task BLE thức dậy ở ngữ cảnh Task thường → gọi led_set_state(false) tắt đèn
    BLE->>GUI: 10. Tự động bắn GATT Notification (led_state = 0x00) cập nhật GUI về TẮT
```

---

## Bài 1: Component `.slcp`, `slc generate` và các file `config/`

### 1.1 Ý tưởng cốt lõi
Trên Simplicity SDK, bạn **không** tự tay viết code khởi tạo hàng chục file driver hay tự thêm từng thư viện BLE vào CMake. Mọi thứ bắt đầu từ tệp kê khai [aiml_soc_voice_control_light_blink_concurrent_efr32_micriumos.slcp](../firmware/aiml_soc_voice_control_light_blink_concurrent_efr32_micriumos.slcp).

### 1.2 Các nhóm khai báo quan trọng trong `.slcp`
- **`source:` & `include:`** (dòng 24–42): Khai báo file C/C++ tự viết (`app.c`, `led_control.c`, `ble_led_service.c`, `voice_control_light.cc`, `recognize_commands.cc`) để `slc` tự điền vào file CMake.
- **Nhóm component BLE nền:**
  - `bluetooth_stack`, `bluetooth_common`, `bluetooth_crypto`, `bluetooth_crypto_lib_psa`, `gatt_configuration`.
- **4 feature BLE bắt buộc cho thiết bị Peripheral** (nếu thiếu, stack compile được nhưng không chạy quảng bá/kết nối/GATT):
  - `bluetooth_feature_legacy_advertiser` → cấp API quảng bá legacy (`sl_bt_legacy_advertiser_*`).
  - `bluetooth_feature_connection_role_peripheral` → cho phép nhận kết nối từ PC/điện thoại.
  - `bluetooth_feature_gatt_server` → bật GATT Server (`sl_bt_gatt_server_*`).
  - `bluetooth_feature_system` → bật `system_boot` và `sl_bt_external_signal()`.

### 1.3 `slc generate` sinh ra những gì?
| Thư mục / File sinh ra | Vai trò | Có được sửa tay không? |
| --- | --- | --- |
| [sl_component_catalog.h](../firmware/autogen/sl_component_catalog.h) | Bật `#define SL_CATALOG_*_PRESENT` để SDK bật/tắt code qua `#ifdef` | **Không** (tự ghi đè khi generate) |
| [sl_bluetooth_advertiser_config.h](../firmware/config/sl_bluetooth_advertiser_config.h) | `SL_BT_CONFIG_USER_ADVERTISERS = 1` (số bộ quảng bá) | Có thể chỉnh bằng editor |
| [sl_bluetooth_connection_config.h](../firmware/config/sl_bluetooth_connection_config.h) | `SL_BT_CONFIG_MAX_CONNECTIONS = 4`, `SL_BT_CONFIG_CONNECTION_DATA_LENGTH = 251` | Có thể chỉnh |
| [sl_bluetooth_common_config.h](../firmware/config/sl_bluetooth_common_config.h) | `SL_BLUETOOTH_COMMON_BUFFER_MEMORY_SIZE = 3150` (RAM đệm gói BLE) | Có thể chỉnh |
| [sl_bt_rtos_config_s2.h](../firmware/config/sl_bt_rtos_config_s2.h) | Stack & Priority 3 task BLE: LinkLayer (`52`/`1000`), Host (`51`/`2000`), Event (`50`/`1000`) | Có thể chỉnh nếu thiếu stack |
| [aiml_soc_voice_control_light_blink_concurrent_efr32_micriumos.cmake](../firmware/cmake_gcc/aiml_soc_voice_control_light_blink_concurrent_efr32_micriumos.cmake) | Danh sách file nguồn & include cho GCC | **Không** |

> **Ghi chú của tôi (Bài 1):**
> - *Điều cần nhớ:* `.slcp` chọn tính năng → `slc generate` sinh macro bật tính năng trong `autogen/sl_component_catalog.h` và các hằng số cấu hình trong `config/*.h`.

#### Hỏi & Đáp chi tiết (Bài 1)

1. **Câu hỏi:** *Bật `#define SL_CATALOG_*_PRESENT` để SDK bật/tắt code qua `#ifdef` — bật tắt code là sao, code gì? Tôi hiểu `#ifdef` là "nếu định nghĩa rồi thì thôi" phải không nhưng chưa hình dung được liên quan gì đến `#define SL_CATALOG_*_PRESENT`.*
   - **Trả lời:**
     - Bạn đang nhớ nhầm sang **`#ifndef` (if NOT defined — nếu CHƯA định nghĩa)** thường dùng ở đầu file `.h` (include guard) để chống nạp trùng file! Còn **`#ifdef` (if defined — nếu ĐÃ định nghĩa)** có nghĩa ngược lại: **"Nếu cái nhãn này có tồn tại thì mới lấy đoạn code bên dưới đưa vào biên dịch; nếu không có thì xóa bỏ/lờ đi đoạn code đó"**.
     - Bộ Simplicity SDK có hàng trăm tính năng (BLE, Zigbee, MicriumOS, FreeRTOS, AI, LCD...). Mã nguồn của SDK viết chung cho mọi dự án, nên họ bọc từng tính năng trong `#ifdef SL_CATALOG_..._PRESENT`.
     - **Ví dụ thật ngay trong dự án của bạn** — mở [sl_bluetooth_config.h](../firmware/config/sl_bluetooth_config.h) (dòng 41–45) và [sl_bluetooth.c](../firmware/autogen/sl_bluetooth.c) (dòng 59):
       ```c
       // Trong sl_bluetooth_config.h:
       #ifdef SL_CATALOG_BLUETOOTH_FEATURE_CONNECTION_PRESENT
         #include "sl_bluetooth_connection_config.h" // Co cai component Connection -> lay cau hinh 4 ket noi
       #else
         #define SL_BT_CONFIG_MAX_CONNECTIONS (0)    // Khong cai -> tat ket noi (0), tiet kiem RAM/Flash!
       #endif
       ```
       Khi bạn thêm `bluetooth_feature_connection_role_peripheral` vào `.slcp`, công cụ `slc` tự ghi dòng `#define SL_CATALOG_BLUETOOTH_FEATURE_CONNECTION_PRESENT` vào `sl_component_catalog.h`. Nhờ dòng đó, khi build GCC mới "mở khóa" phần code quản lý kết nối BLE trong SDK!

2. **Câu hỏi:** *`SL_BT_CONFIG_CONNECTION_DATA_LENGTH = 251` — cái này là độ dài của cái gì?*
   - **Trả lời:** Đây là **số byte payload tối đa của 1 gói tin vô tuyến BLE ở tầng vật lý/Link Layer** gửi đi trên sóng trong một lần phát (tính năng *BLE Data Length Extension - DLE*):
     - Chuẩn BLE 4.0 cũ giới hạn mỗi gói trên không trung chỉ chở được tối đa **27 bytes** (nếu gửi 100 bytes phải cắt làm 4 gói nhỏ, tốn thời gian chờ giữa các gói).
     - Từ BLE 4.2 / 5.x trở lên, con số này mở rộng tối đa lên **251 bytes**. Đặt `251` giúp khi EFR32 và PC thương lượng kết nối, hai bên ưu tiên khung truyền lớn nhất để gửi dữ liệu nhanh và ít tốn năng lượng hơn.

3. **Câu hỏi:** *`SL_BLUETOOTH_COMMON_BUFFER_MEMORY_SIZE = 3150` (RAM đệm gói BLE) — gói BLE là dữ liệu giao tiếp truyền bên ngoài hay dữ liệu để chạy, duy trì cấu trúc BLE nội bộ?*
   - **Trả lời:** Chủ yếu là **vùng đệm động (buffer pool) cho các gói tin giao tiếp ra/vào và sự kiện chờ xử lý giữa các tầng**, cộng một phần nhỏ quản lý phiên truyền:
     - Khi sóng vô tuyến nhận được gói Write từ Python GUI, hoặc khi code của bạn gọi `send_notification()`, dữ liệu chưa thể bay đi/xử lý ngay trong 0 giây mà phải xếp hàng trong vùng RAM `3150 bytes` này chờ đến đúng khe thời gian phát sóng (*connection interval*) hoặc chờ task RTOS đọc ra.
     - Còn các cấu trúc cố định của BLE (như bảng trạng thái của 4 kết nối, 1 bộ quảng bá, stack của 3 task BLE) đã có vùng RAM riêng theo từng thông số `MAX_CONNECTIONS`, `USER_ADVERTISERS` và `TASK_STACK_SIZE`.

4. **Câu hỏi:** *BLE: LinkLayer (`52`/`1000`), Host (`51`/`2000`), Event (`50`/`1000`) — nêu sơ bộ nội dung, chức năng của 3 task này.*
   - **Trả lời:** Silicon Labs chia BLE thành 3 tầng tương ứng 3 task MicriumOS có độ ưu tiên giảm dần (`52 > 51 > 50`, số càng lớn ưu tiên càng cao trong cấu hình CMSIS-RTOS2 này):
     - **1. `Bluetooth linklayer` (prio `52`, stack `1000 B`):** Tầng sát phần cứng thu phát sóng RF nhất. Nó điều khiển bộ thu phát radio nhảy kênh tần số, phát gói quảng bá đúng mỗi `100 ms`, giữ nhịp kết nối với PC chính xác tới từng micro-giây, kiểm tra lỗi CRC trên sóng và gửi ACK phần cứng. Phải có ưu tiên cao nhất (`52`) vì trễ vài mili-giây là đứt kết nối BLE ngay.
     - **2. `Bluetooth stack` / Host Stack (prio `51`, stack `2000 B`):** Bộ não xử lý luật giao thức BLE tầng trên (GAP, L2CAP, ATT, GATT Server). Nó ghép/tách gói tin, tra bảng `gatt_db` xem PC đang hỏi Handle số mấy, kiểm tra quyền Read/Write. Khi cần hỏi code của bạn (ví dụ characteristic `type="user"`), nó tạo một bản tin sự kiện (`sl_bt_msg_t`) bỏ vào hàng đợi.
     - **3. `Bluetooth event handler` (prio `50`, stack `1000 B`):** Cầu nối sang code ứng dụng của bạn. Task này nằm chờ hàng đợi sự kiện từ Host Stack; hễ có sự kiện mới là nó rút ra và gọi hàm `sl_bt_on_event(evt)` trong `ble_led_service.c`. Việc tách riêng task `50` này giúp nếu code trong `sl_bt_on_event()` xử lý hơi tốn vài mili-giây thì LinkLayer (`52`) và Host (`51`) vẫn cắt ngang để giữ sóng BLE không bị rớt!

   - **Câu hỏi nối tiếp (4b):** *Tại sao cần `Bluetooth event handler` — tôi tưởng sự kiện được thực hiện luôn trong `Bluetooth stack` chứ, hay đây là bộ điều khiển luồng? Tôi vẫn chưa hiểu giao tiếp giữa 3 task này. Cho tôi xem 1 flow xử lý đi qua cả 3 task?*
   - **Trả lời (theo đúng mã nguồn `sl_bt_rtos_adaptation.c` của SDK):**
     1. **Tại sao KHÔNG gọi luôn `sl_bt_on_event()` bên trong `Bluetooth stack (51)` mà phải đẻ thêm task `Bluetooth event handler (50)`?**
        - **Chống nghẽn giao thức BLE:** Bên trong `sl_bt_on_event()`, code người dùng thường gọi `printf()` ra UART, khóa `led_mutex`, đọc cảm biến... Nếu chạy chung trong `Bluetooth stack (51)`, suốt thời gian hàm của bạn đang bận hoặc chờ mutex thì vòng lặp lõi `sl_bt_run()` của Host Stack bị **đóng băng**, không thể nhận/xử lý gói tin BLE mới bay tới. Nhờ tách sang task riêng có ưu tiên thấp hơn (`50 < 51 < 52`), hễ có gói tin vô tuyến mới, `LinkLayer (52)` và `Bluetooth stack (51)` lập tức **cắt ngang (preempt)** `sl_bt_on_event()` để giữ kết nối sống trước, xong việc mới trả CPU cho `sl_bt_on_event()` chạy tiếp.
        - **Kiến trúc "1 ông chủ duy nhất" cho mọi lệnh `sl_bt_*`:** Bộ nhớ nội bộ của BLE Stack không cho phép nhiều task cùng sửa trực tiếp. Khi bạn gọi lệnh như `sl_bt_gatt_server_send_user_write_response()` hay `sl_bt_gatt_server_send_notification()` từ `Event Handler (50)` (hoặc task khác), hàm đó thực chất **không tự chạy**, mà đóng gói yêu cầu gửi sang nhờ `Bluetooth stack (51)` chạy hộ rồi chờ kết quả!
     2. **3 Task này nói chuyện với nhau bằng công cụ gì?**
        Mỗi task được gắn 1 cặp **"Cờ sự kiện + Semaphore đánh thức"** (`event_flags` + `wakeup_semaphore_id` nhị phân):
        - Khi rảnh, cả 3 task đều gọi `osSemaphoreAcquire(..., osWaitForever)` nên **ngủ hoàn toàn (tốn 0% CPU)**.
        - Khi Task A muốn giao việc cho Task B: Task A bật bit cờ trong `B.event_flags` rồi gọi `osSemaphoreRelease(B.wakeup_semaphore_id)` để gõ cửa đánh thức Task B dậy.
        - Riêng giữa `Bluetooth stack (51)` và `Event Handler (50)` có thêm **1 hòm thư bản tin dùng chung `bluetooth_evt_instance`** (để chuyển event lên `sl_bt_on_event`) và cặp **`bgapi_mutex_id` + `bgapi_response_semaphore_id`** (để gửi lệnh `sl_bt_*` ngược xuống Host Stack).

     3. **Flow thực tế xuyên qua cả 3 Task — Khi bạn bấm nút "BẬT ĐÈN" trên Python GUI (gửi gói Write `0x01` xuống `gattdb_led_state`, Handle `21`):**

```mermaid
sequenceDiagram
    participant RF as "Radio IRQ (Phan cung RF)"
    participant LL as "Task 1: LinkLayer (prio 52)"
    participant HS as "Task 2: Bluetooth stack (prio 51)"
    participant EH as "Task 3: Event handler (prio 50)"
    participant LED as "led_control.c (PWM)"

    RF->>LL: 1. Ngat thu duoc goi RF -> phat co LINKLAYER_WAKEUP + Release Sem
    LL->>LL: 2. Thuc day chay sl_bt_priority_handle(): check CRC, gui ACK song RF
    LL->>HS: 3. Day goi thô len Host -> phat co BLUETOOTH_WAKEUP + Release Sem
    HS->>HS: 4. Chay sl_bt_run(): giai ma ATT Write vao Handle 21 (datatype=0x07 user)
    HS->>EH: 5. Ghi bluetooth_evt_instance + phat co EVENT_WAITING danh thuc Task 3
    EH->>EH: 6. Goi sl_bt_on_event() -> handle_user_write_request()
    EH->>LED: 7. Goi led_set_state(true) -> Lock mutex -> Bat PWM LED0 -> Unlock
    EH->>HS: 8. Goi send_user_write_response(): phat co COMMAND_WAITING + cho bgapi_response_sem
    HS->>LL: 9. Preempt Task 3! Tao goi ATT Write Response -> giao LinkLayer phat RF
    HS->>EH: 10. Nha bgapi_response_sem -> Task 3 ket thuc va bao co EVENT_HANDLED cho Task 2
```

5. **Câu hỏi:** *Các thông số config phía trên được lập trình viên thống nhất và compiler thay vào code phải không?*
   - **Trả lời:** **Chính xác 100%!** Các dòng `#define` trong `firmware/config/*.h` là hằng số cấu hình lúc biên dịch (*compile-time configuration*). Ngay bước đầu tiên khi bấm build, bộ tiền xử lý (**C Preprocessor**) của trình biên dịch GCC sẽ quét mã nguồn và **thay thế trực tiếp các chữ như `SL_BT_CONFIG_MAX_CONNECTIONS` bằng con số `4`** vào công thức khai báo mảng/struct của SDK, sau đó mới dịch sang mã máy. Nhờ vậy kích thước RAM được chốt cứng và tối ưu ngay khi build.

## Bài 2: Thiết kế GATT Database (`.btconf` → `gatt_db.h` / `gatt_db.c`)

### 2.1 Khái niệm nhanh
- **GATT (Generic Attribute Profile):** Cấu trúc dạng cây `Service` → `Characteristic` → `Descriptor` (ví dụ `0x2902` CCCD dùng để bật/tắt Notify).
- **Peripheral (EFR32):** Đóng vai trò **GATT Server** (nơi lưu/cung cấp dữ liệu).
- **Central (Python GUI):** Đóng vai trò **GATT Client** (nơi quét, kết nối, đọc/ghi và đăng ký Notify).

### 2.2 Phân tích [gatt_configuration.btconf](../firmware/config/btconf/gatt_configuration.btconf)
1. **Device Name (`2A00`):** đổi thành `"EFR32 VoiceLED"` (`length="14"`).
2. **Service `LED Control Service`:** UUID `a1b2c3d4-e5f6-4789-9012-3456789abc00`, đặt `advertise="true"` để UUID dịch vụ xuất hiện ngay trong gói quảng bá.
3. **3 Characteristic với `type="user"`:**
   - Tại sao dùng **`type="user"`** thay vì `type="hex"`?
     Với `type="user"`, stack BLE **không giữ giá trị tĩnh**, mà chuyển mọi yêu cầu Đọc/Ghi thành sự kiện để hàm C của bạn tự trả lời từ `led_control` và kiểm tra dữ liệu hợp lệ.
   - Bảng tra cứu 3 Characteristic & Handle trong [gatt_db.h](../firmware/autogen/gatt_db.h):

| Characteristic | Macro trong `gatt_db.h` | Handle | UUID 128-bit | Quyền | Payload |
| --- | --- | --- | --- | --- | --- |
| LED State | `gattdb_led_state` | `21` (`0x15`) | `...abc01` | Read, Write, Notify | `1B uint8`: `0x00` OFF / `0x01` ON |
| LED Brightness | `gattdb_led_brightness` | `24` (`0x18`) | `...abc02` | Read, Write, Notify | `1B uint8`: `0..100` (%) |
| LED Timer | `gattdb_led_timer` | `27` (`0x1b`) | `...abc03` | Read, Write | `5B <BI`: `[action:1B][sec:4B LE]` |

### 2.3 Điều thú vị trong [gatt_db.c](../firmware/autogen/gatt_db.c)
- UUID 128-bit ở XML viết thuận (`a1b2c3d4-...-3456789abc01`), nhưng trong mảng `gattdb_uuidtable_128_map[]` (dòng 25–30) bị đảo ngược byte hoàn toàn sang **little-endian** (`0x01, 0xbc, 0x9a, ..., 0xa1`).
- Cả 3 characteristic `type="user"` đều có `.datatype = 0x07` và `.dynamicdata = NULL` trong `gattdb_attributes_map[]` (dòng 102, 105, 108).

> **Ghi chú của tôi (Bài 2):**

#### Hỏi & Đáp chi tiết (Bài 2)

1. **Câu hỏi:** *Giải thích rõ hơn về ý nghĩa định nghĩa của Server/Service và Characteristic — nó có phải là cấu trúc tổ chức dữ liệu không, liên kết giữa chúng ra sao, và 2 cấu trúc này chỉ có ở bên phát là EFR32 phải không? Có thể dùng hình vẽ để mô tả dữ liệu trong file `gatt_db` được không?*
   - **Trả lời:**
     - **Phân biệt rõ `GATT Server` và `Service` (hai chữ dễ nhầm):**
       - **GATT Server** là **vai trò của chiếc mạch giữ kho dữ liệu** (ở đây là **EFR32**). Còn **Python GUI trên PC** là **GATT Client** (khách vào kho xem và sửa dữ liệu).
       - **Service (Dịch vụ)** và **Characteristic (Đặc tính)** đúng là **cấu trúc tổ chức dữ liệu có phân cấp và liên kết chặt chẽ theo hình cây** (giống hệt **Thư mục** và **Biến dữ liệu** bên trong thư mục đó):
         - **Service** chỉ là cái "thư mục / nhóm chức năng" gom các biến có chung mục đích lại với nhau (ví dụ `LED Control Service` gom tất cả những gì điều khiển đèn; `Device Information` gom tên hãng sản xuất, System ID). Bản thân Service không chứa giá trị bật/tắt đèn.
         - **Characteristic** nằm **trực thuộc bên trong một Service**, mới là **ô biến thực sự** mà PC đọc, ghi hoặc nhận thông báo (ví dụ `LED State`, `LED Brightness`, `LED Timer`). Bên dưới Characteristic nếu có Notify sẽ gắn thêm "công tắc" **Descriptor CCCD (`0x2902`)**.
     - **Cấu trúc này chỉ nằm ở EFR32 hay có ở cả bên nhận (PC)?**
       - **Bảng dữ liệu gốc (`gatt_db`) chỉ được khai báo và lưu cố định trong bộ nhớ của GATT Server (EFR32)**.
       - Bên **Python GUI (PC)** lúc chưa kết nối thì **chưa có bảng này** (PC chỉ biết trước các chuỗi UUID quy ước trong `gui/protocol.py`). Ngay giây đầu tiên khi vừa kết nối BLE thành công, thư viện `bleak` trên PC tự động gửi gói tin hỏi EFR32 từ dòng số `1` đến dòng số `27` (*quá trình này gọi là GATT Service Discovery*) để chép "sơ đồ mục lục" (UUID nào ứng với Handle số mấy) về RAM của PC, rồi từ đó mới đọc/ghi được!
       - *(Mở rộng nhỏ: Trong dự án này EFR32 vừa là bên phát quảng bá — Peripheral — vừa là GATT Server. Trong 99% mạch cảm biến/IoT đều gộp như vậy, dù về mặt lý thuyết chuẩn BLE cho phép đảo vai trò sau khi kết nối.)*

     - **Hình vẽ cấu trúc thực tế của bảng `gattdb_attributes_map[]` (27 dòng) trong [gatt_db.c](../firmware/autogen/gatt_db.c):**
       Khi `slc generate` dịch file XML `.btconf` sang C, cây phân cấp được **trải phẳng thành một bảng gồm đúng 27 dòng đánh số `handle` từ `1` (`0x01`) đến `27` (`0x1b`)**. Mỗi Characteristic chiếm **2 hoặc 3 dòng liên tiếp** (1 dòng khai báo đầu mục + 1 dòng giá trị + 1 dòng công tắc CCCD nếu có Notify):

```mermaid
flowchart TD
    DB["gattdb_attributes_map[] trong gatt_db.c (27 dong: Handle 1 -> 27)"]

    S1["Service 1: Generic Attribute (0x1801) | Handle 1..8 (Service Changed, DB Hash...)"]
    S2["Service 2: Generic Access (0x1800) | Handle 9..13 (Handle 11 = 'EFR32 VoiceLED')"]
    S3["Service 3: Device Information (0x180A) | Handle 14..18 (Handle 16 = 'Silicon Labs', Handle 18 = System ID)"]
    S4["Service 4: LED Control Service (...abc00) | Handle 19 (0x13) - Primary Service Declaration"]

    DB --> S1
    DB --> S2
    DB --> S3
    DB --> S4

    C1["Characteristic 1: LED State (...abc01)\nHandle 20: Declaration (R/W/Notify)\nHandle 21 [gattdb_led_state]: Value (type=user)\nHandle 22: CCCD 0x2902 (Cong tac Notify)"]
    C2["Characteristic 2: LED Brightness (...abc02)\nHandle 23: Declaration (R/W/Notify)\nHandle 24 [gattdb_led_brightness]: Value (type=user)\nHandle 25: CCCD 0x2902 (Cong tac Notify)"]
    C3["Characteristic 3: LED Timer (...abc03)\nHandle 26: Declaration (R/W, khong co Notify)\nHandle 27 [gattdb_led_timer]: Value 5B (type=user)"]

    S4 --> C1
    S4 --> C2
    S4 --> C3
```

> *Nhìn sơ đồ trên bạn sẽ thấy vì sao trong [gatt_db.h](../firmware/autogen/gatt_db.h) các số Handle nhảy cách nhau 3 đơn vị (`gattdb_led_state = 21`, `gattdb_led_brightness = 24`, `gattdb_led_timer = 27`): vì xen giữa `21` và `24` chính là dòng `22` (CCCD của State) và dòng `23` (khai báo đầu mục của Brightness)!*

2. **Ghi chú của bạn về CCCD (`0x2902`) — *Chuẩn xác 100%!*:**
   - *Client Characteristic Configuration* (viết tắt CCCD, mã `0x2902`) dịch ra là Cấu hình Đặc tính phía Client.
   - Hiểu đơn giản nhất, nó là một cái **"công tắc"** nằm bên dưới một Characteristic trên Server (EFR32), dùng để Client (Python GUI) tự bật hoặc tắt chế độ nhận dữ liệu tự động từ Server.
   - Theo luật của BLE, Server (EFR32) không được phép tự tiện bắn thông báo (Notify/Indicate) liên tục lên Client khi Client chưa yêu cầu (để tránh tốn pin và spam dữ liệu). Do đó, khi mới kết nối, công tắc này mặc định ở trạng thái tắt. Khi nào Python GUI sẵn sàng nhận dữ liệu, nó sẽ ghi giá trị vào ô Client Characteristic Configuration này:
     - `0x0000`: Tắt hết (Server im lặng, không tự gửi).
     - `0x0001`: Bật **Notify** (Server tự gửi dữ liệu mỗi khi có thay đổi, gửi xong là thôi, không cần Client xác nhận).
     - `0x0002`: Bật **Indicate** (Server tự gửi và bắt buộc chờ Client báo lại "đã nhận" thì mới gửi gói tiếp theo).
   - **Liên kết thẳng vào code của chúng ta:** Khi Python GUI gọi `await client.start_notify(UUID_LED_STATE, ...)`, thư viện `bleak` tự động ghi `0x0001` vào Handle `22` (CCCD của `LED State`). Ngay lập tức BLE Stack bắn sự kiện `sl_bt_evt_gatt_server_characteristic_status_id` vào [ble_led_service.c](../firmware/ble_led_service.c) (dòng 353–368) để bật biến `state_notify_enabled = true`!

3. **Câu hỏi (đọc trực tiếp `gatt_db.c`):** *Tôi quên mất ý nghĩa các đề mục trong bảng GATT rồi, `handle` để làm gì? Có thể định nghĩa lại các mục trong bảng không? Sao ở trên `gattdb_uuidtable_16_map[]` khai báo theo mảng mà ở dưới không thấy dùng tên mảng đó — hay 2 cái không liên quan? Móc nối các định nghĩa `handle`, `.characteristic` và `attributes` ra sao? `sli_bt_gattdb_attribute_t gattdb_attributes_map[]` có phải 1 mảng lưu các struct cùng kiểu gọi là các attributes không, và sao các attributes này lại chứa `&gattdb_attribute_field_*`?*
   - **Trả lời (Giải phẫu tận gốc file C [gatt_db.c](../firmware/autogen/gatt_db.c) và `sli_bt_gattdb_def.h`):**

     #### A. Phân biệt `Handle` (khác với `Handler`!) và `Attribute`
     - **`Attribute` (Thuộc tính):** Ở tầng thấp ATT của BLE, mọi thứ (từ tên Service, tiêu đề Characteristic, giá trị đèn, cho đến công tắc CCCD) đều được quy hết về một khái niệm duy nhất là **1 dòng trong bảng**, gọi là **1 Attribute**.
     - **`Handle` (Số thứ tự dòng / Địa chỉ ô nhớ — *không phải* `Handler` là hàm xử lý sự kiện)+:**
       - Mỗi dòng `Attribute` được đánh một mã số nguyên `uint16_t` tăng dần `1, 2, 3... 27` (trong `gatt_db.c` viết hệ hex là `0x01..0x1b`). Con số đó gọi là **`Handle`**.
       - **Tại sao phải sinh ra `Handle` trong khi đã có `UUID`?** Vì UUID tùy chỉnh dài tới **16 bytes** (`128-bit`). Nếu mỗi lần bật/tắt đèn hay gửi Notify trên sóng vô tuyến mà phải truyền kèm 16 bytes UUID thì gói tin quá nặng và tốn pin. Thay vào đó: lúc mới kết nối, PC quét bảng 1 lần để nhớ *"UUID `...abc01` nằm ở dòng `Handle = 21` (`0x15`)"*; từ đó về sau, mọi gói Đọc/Ghi/Notify bay trên sóng và mọi biến `req->characteristic` trong code C **chỉ dùng con số 2 bytes `Handle = 21` (`gattdb_led_state`)** để chỉ danh!
     - **Móc nối `Service` → `Characteristic` → `Attribute`:**
       Một **Characteristic** không phải 1 dòng đơn lẻ, mà là **một cụm 2–3 dòng `Attribute` nằm liền kề nhau** trong mảng `gattdb_attributes_map[]`:
       1. **Dòng khai báo đầu mục (Characteristic Declaration — ví dụ Handle `0x14` / `20`):** đóng vai trò "nhãn mở đầu" báo cho Client biết: *"Bắt đầu một Characteristic mới có quyền Read+Write+Notify, giá trị nằm ngay dòng dưới"*.
       2. **Dòng chứa giá trị (Characteristic Value — ví dụ Handle `0x15` / `21` = `gattdb_led_state`):** dòng thực sự mang dữ liệu `0/1` của đèn.
       3. **Dòng công tắc CCCD (Descriptor — ví dụ Handle `0x16` / `22`):** dòng lưu cấu hình bật/tắt Notify `0x0000` / `0x0001`.

     #### B. Tại sao `gattdb_uuidtable_16_map[]` nhìn tưởng không dùng nhưng thực ra được dùng ở MỌI dòng?
     Nếu bạn kéo xuống cuối file [gatt_db.c](../firmware/autogen/gatt_db.c) (dòng 111–125), bạn sẽ thấy struct tổng `gattdb` gom cả 3 mảng lại với nhau:
     ```c
     GATT_HEADER(const sli_bt_gattdb_t gattdb) = {
       .attributes = gattdb_attributes_map,   // Bang 27 dong Attribute
       .uuid16     = gattdb_uuidtable_16_map, // Bang 11 ma UUID 16-bit chuan BLE (index 0..10)
       .uuid128    = gattdb_uuidtable_128_map // Bang 3 ma UUID 128-bit tu dinh nghia (index 0..2)
       ...
     };
     ```
     Và bí mật nằm ở cột **`.uuid`** (và **`.char_uuid`**) trong từng dòng của `gattdb_attributes_map[]` — con số ở đó **không phải mã UUID trực tiếp, mà là CHỈ SỐ MẢNG (index)** trỏ ngược lên 2 bảng UUID ở đầu file để tiết kiệm bộ nhớ Flash:
     - **Khi không bật bit `0x8000` (`0x0000` .. `0x000a`) → tra bảng `gattdb_uuidtable_16_map[index]`:**
       - `.uuid = 0x0000` → phần tử `[0]` = `0x2800` (*Primary Service Declaration*).
       - `.uuid = 0x0002` → phần tử `[2]` = `0x2803` (*Characteristic Declaration*).
       - `.uuid = 0x0003` → phần tử `[3]` = `0x2a00` (*Device Name*).
       - `.uuid = 0x000a` (tức số `10`) → phần tử `[10]` = `0x2902` (*CCCD Descriptor*).
     - **Khi BẬT cờ bit cao `0x8000` (`0x8000`, `0x8001`, `0x8002` ở dòng 101–108) → tra bảng `gattdb_uuidtable_128_map[index]`:**
       - `0x8000` → cờ `0x8000` báo "UUID 128-bit", lấy cụm 16-byte thứ `[0]` (`...abc01` — `LED State`).
       - `0x8001` → cụm 16-byte thứ `[1]` (`...abc02` — `LED Brightness`).
       - `0x8002` → cụm 16-byte thứ `[2]` (`...abc03` — `LED Timer`).

     #### C. Giải mã struct `sli_bt_gattdb_attribute_t` và các con trỏ `&gattdb_attribute_field_*`
     - **Đúng như bạn nhận xét:** `gattdb_attributes_map[]` là **một mảng gồm 27 phần tử struct cùng kiểu `sli_bt_gattdb_attribute_t`** (định nghĩa trong header SDK `sli_bt_gattdb_def.h`).
     - **Bài toán thiết kế C:** Trong C, mọi phần tử của mảng bắt buộc có **kích thước byte bằng hệt nhau**. Nhưng dữ liệu mỗi dòng lại dài ngắn rất khác nhau (`"EFR32 VoiceLED"` dài 14 bytes, UUID Service dài 16 bytes, dòng tiêu đề chỉ 3 bytes, còn dòng `type="user"` không lưu byte nào!).
     - **Cách SDK giải quyết:** Trong struct `sli_bt_gattdb_attribute_t`, ngoài các cột chung (`.handle`, `.uuid`, `.permissions`, `.caps`, `.datatype`, `.state`), phần cuối là một **`union`** (vùng nhớ đa hình — tùy giá trị `.datatype` mà dùng 1 trong các nhánh sau):

| Giá trị `.datatype` | Nhánh `union` được dùng | Ý nghĩa & Vì sao có `&gattdb_attribute_field_*`? | Ví dụ thực tế trong `gatt_db.c` |
| --- | --- | --- | --- |
| `0x00` | `.constdata = &gattdb_attribute_field_X` | **Dữ liệu hằng số trong Flash:** Mảng byte thực tế được tách ra biến `const` riêng ở đầu file, trong bảng chỉ lưu **địa chỉ con trỏ `&...`** (4 bytes) trỏ tới biến đó. | Handle `0x13` (19): trỏ tới `&gattdb_attribute_field_18` chứa 16 bytes UUID `...abc00` của `LED Control Service`. |
| `0x01` | `.dynamicdata = &gattdb_attribute_field_X` | **Dữ liệu biến trong RAM do Stack tự giữ:** Tách mảng byte ra vùng RAM riêng ở đầu file, bảng lưu con trỏ `&...` trỏ tới nó. | Handle `0x0b` (11): trỏ tới `&gattdb_attribute_field_10` chứa 14 bytes `"EFR32 VoiceLED"`. |
| `0x05` | `.characteristic = { .properties, .char_uuid }` | **Dòng tiêu đề Characteristic:** Chỉ gồm `properties` (`0x1a` = Read `0x02` + Write `0x08` + Notify `0x10`) và index UUID giá trị, nhỏ gọn nên nhét thẳng vào `union`, không cần tách biến `field_*`. | Handle `0x14` (20): tiêu đề của `LED State` (`.properties = 0x1a, .char_uuid = 0x8000`). |
| `0x03` | `.configdata = { .flags, .clientconfig_index }` | **Dòng công tắc CCCD (`0x2902`):** Nhét thẳng thông tin cờ Notify (`0x01`) và số thứ tự ô lưu trạng thái CCCD vào `union`. | Handle `0x16` (22): CCCD của `LED State`. |
| `0x07` | `.dynamicdata = NULL` | **Dòng giá trị `type="user"`:** Không cấp phát biến `field_*` nào cả (`NULL`)! Khi gặp `.datatype == 0x07`, BLE Stack đẩy thẳng sự kiện `user_read_request` / `user_write_request` sang `ble_led_service.c`. | Handle `0x15` (21), `0x18` (24), `0x1b` (27): 3 đặc tính LED của chúng ta! |

```mermaid
flowchart LR
    GATTDB["static_gattdb -> gattdb"] --> U16["gattdb_uuidtable_16_map[]\n[0]=0x2800, [2]=0x2803, [10]=0x2902"]
    GATTDB --> U128["gattdb_uuidtable_128_map[]\n[0]=...abc01, [1]=...abc02, [2]=...abc03"]
    GATTDB --> ATTR["gattdb_attributes_map[27]"]

    ATTR --> H19["Handle 19 (0x13)\n.uuid=0x0000 -> [0] 0x2800\n.datatype=0x00 (.constdata)"]
    H19 --> F18["&gattdb_attribute_field_18\n(16B UUID Service ...abc00 trong Flash)"]

    ATTR --> H20["Handle 20 (0x14)\n.uuid=0x0002 -> [2] 0x2803\n.datatype=0x05 (.characteristic)\nprops=0x1a, char_uuid=0x8000"]

    ATTR --> H21["Handle 21 (0x15) = gattdb_led_state\n.uuid=0x8000 -> 128-bit [0] ...abc01\n.datatype=0x07 (type=user)\n.dynamicdata = NULL"]
    H21 -->|"Stack goi callback"| EVT["sl_bt_on_event()\nuser_read / user_write_request"]

    ATTR --> H22["Handle 22 (0x16)\n.uuid=0x000a -> [10] 0x2902 (CCCD)\n.datatype=0x03 (.configdata)"]
```

---

## Bài 3: Chuỗi khởi động chip & các Task MicriumOS

### 3.1 Đi từ Reset đến `sl_bt_on_event()` theo đúng thứ tự thực thi
1. **Trước `main()`** ([sl_event_handler.c](../firmware/autogen/sl_event_handler.c)):
   - `sli_stack_permanent_allocation()` → `sli_bt_stack_permanent_allocation()`: cấp phát RAM tĩnh cho stack BLE, tạo mutex nội bộ `bluetooth_mutex_id` và đăng ký 3 thread BLE.
   - `sl_kernel_start()` → `osKernelStart()`: khởi chạy nhân MicriumOS; task khởi động `start_task_handler` (`osPriorityRealtime7`) gọi vào `main()`.
2. **Trong [main.c](../firmware/main.c):**
   - `sl_main_second_stage_init()` chạy 4 pha:
     1. `sl_platform_init()` (Clock, GPIO/Board, DMA).
     2. `sl_driver_init()` → `sl_pwm_init_instances()` ([sl_pwm_init.c](../firmware/autogen/sl_pwm_init.c)) khởi tạo `TIMER0` cho `sl_pwm_led0`.
     3. `sl_service_init()` (VCOM EUSART0, HFXO, Crypto/PSA).
     4. `sl_stack_init()` → `sli_bt_stack_functional_init()` đánh thức task Bluetooth Host & Link Layer.
   - `app_init()` ([app.c](../firmware/app.c)):
     1. `led_init()` → tạo `led_mutex`, bật `sl_pwm_start(&sl_pwm_led0)` với duty `0%`.
     2. `ble_led_service_init()` → gắn `on_led_changed_callback` vào `led_control`.
     3. `voice_control_light_init()` → tạo `voice control light task`.
   - `main()` kết thúc → `start_task_handler` tự hủy (`osThreadTerminate`).

### 3.2 Các Task đang chạy song song trong MicriumOS
| STT | Tên Task | Priority | Stack | Nhiệm vụ chính |
| --- | --- | --- | --- | --- |
| 1 | `Bluetooth linklayer` | `52` | `1000 B` | Xử lý timing vô tuyến BLE cấp thấp |
| 2 | `Bluetooth stack` | `51` | `2000 B` | Xử lý giao thức Host (GAP, GATT, L2CAP) |
| 3 | `Bluetooth event handler` | `50` | `1000 B` | Lấy event từ stack, gọi `sl_bt_on_event(evt)` |
| 4 | `voice control light task` | `20` | `512 words` | Thu âm I2S/DMA, chạy model KWS, gọi `led_set_state()` |

> **Lưu ý stack size:** Task `Bluetooth event handler` mặc định chỉ có `1000` bytes stack! Do đó bên trong `sl_bt_on_event()` không nên khai báo mảng cục bộ lớn hay xử lý nặng.

> **Ghi chú của tôi (Bài 3):**
> - *Vì sao không gọi lệnh `sl_bt_*` trong `app_init()`?* ..................................
> - *Task nào có quyền ưu tiên cao hơn giữa AI và BLE?* ......................................

---

## Bài 4: Giải phẫu từng câu lệnh trong [ble_led_service.c](../firmware/ble_led_service.c)

Hàm trung tâm là `void sl_bt_on_event(sl_bt_msg_t *evt)` (dòng 316–385), ghi đè hàm `SL_WEAK` trong [sl_bluetooth.c](../firmware/autogen/sl_bluetooth.c).

### 4.1 Vòng đời kết nối & Quảng bá
1. **`sl_bt_evt_system_boot_id` (dòng 321–334):**
   - Chỉ sau event này radio mới sẵn sàng nhận lệnh `sl_bt_*`.
   - `sl_bt_advertiser_create_set(&advertising_set_handle)` → tạo 1 handle quảng bá.
   - `sl_bt_advertiser_set_timing(..., 160u, 160u, 0u, 0u)` → `160 * 0.625 ms = 100 ms`.
   - `start_advertising()` gọi `sl_bt_legacy_advertiser_generate_data()` (lấy tên & UUID từ `gatt_db`) rồi `sl_bt_legacy_advertiser_start(..., connectable)`.
2. **`sl_bt_evt_connection_opened_id` (dòng 336–342):**
   - Lưu `active_connection`, đặt lại `state_notify_enabled = false`, `brightness_notify_enabled = false`.
3. **`sl_bt_evt_connection_closed_id` (dòng 344–351):**
   - Reset `active_connection = 0xFFu`, tắt các cờ Notify, và **gọi lại `start_advertising()`** (nếu quên bước này, ngắt kết nối xong kit sẽ "biến mất" khỏi danh sách quét BLE cho đến khi reset).

### 4.2 Theo dõi đăng ký Notify & Xử lý Read/Write User
1. **`sl_bt_evt_gatt_server_characteristic_status_id` (dòng 353–368):**
   - Khi `status_flags == sl_bt_gatt_server_client_config`, kiểm tra bit `sl_bt_gatt_server_notification` để bật/tắt `state_notify_enabled` (nếu là `gattdb_led_state`) hoặc `brightness_notify_enabled` (nếu là `gattdb_led_brightness`).
2. **`sl_bt_evt_gatt_server_user_read_request_id` → `handle_user_read_request()` (dòng 138–193):**
   - Kiểm tra `req->offset != 0u` → trả `ATT_ERR_INVALID_OFFSET` (`0x0B`).
   - Đọc dữ liệu thật từ `led_get_state()`, `led_get_brightness()`, `get_remaining_timer_seconds()`.
   - Gọi `sl_bt_gatt_server_send_user_read_response()` (bắt buộc trả lời trong vòng **30 giây**).
3. **`sl_bt_evt_gatt_server_user_write_request_id` → `handle_user_write_request()` (dòng 195–241):**
   - Kiểm tra chiều dài (`1B` hoặc `5B`) và giá trị hợp lệ (`<= 1`, `<= 100`, `<= 86400s`).
   - Gọi `led_set_state()`, `led_set_brightness()` hoặc `configure_led_timer()`.
   - Chỉ gọi `sl_bt_gatt_server_send_user_write_response()` khi `req->att_opcode == sl_bt_gatt_write_request` (nếu client gửi Write Without Response `0x52` thì không gửi response).

> **Ghi chú của tôi (Bài 4):**
> - *Điều gì xảy ra nếu quên `start_advertising()` ở `connection_closed`?* ......................
> - *Khi nào gọi `send_user_write_response()`?* .............................................

---

## Bài 5: Mutex (`led_control.c`), Sleep Timer & `sl_bt_external_signal()`

### 5.1 Tại sao [led_control.c](../firmware/led_control.c) cần `lock_led()` / `unlock_led()`?
- Vì task BLE (priority `50`) có thể ngắt ngang (preempt) bất kỳ lúc nào khi task AI (priority `20`) đang chạy dở hàm đổi trạng thái LED.
- `led_mutex` đảm bảo 3 bước **(kiểm tra đổi giá trị → cập nhật biến `led_state_on` / `led_brightness_percent` → ghi thanh ghi PWM `sl_pwm_set_duty_cycle`)** diễn ra trọn vẹn, không bao giờ xảy ra cảnh biến báo TẮT mà đèn thật vẫn SÁNG.
- **Quy tắc chống Deadlock:** Luôn `unlock_led()` **trước** khi gọi `cb(...)` (`on_led_changed_callback`), để không giữ `led_mutex` trong lúc gọi vào hệ thống BLE.

### 5.2 Sleep Timer không chặn & Cầu nối `sl_bt_external_signal()`
- Trong [os_cfg.h](../firmware/config/os_cfg.h), `OS_CFG_TMR_EN = 0`, còn `sl_sleeptimer` đã bật sẵn trên phần cứng RTC/SYSRTC.
- Khi hẹn giờ (`configure_led_timer()` dòng 92–136): đổi giây sang tick (`seconds * sl_sleeptimer_get_timer_frequency()`) rồi gọi `sl_sleeptimer_start_timer()`.
- Khi hết giờ, `on_sleep_timer_expired()` chạy trong **ngữ cảnh ngắt (ISR)** → tuyệt đối không khóa mutex hay gọi API gửi gói BLE trực tiếp ở đây. Nó chỉ gọi **`sl_bt_external_signal(BLE_EXT_SIG_TIMER_EXPIRED)`**.
- Tương tự, khi AI đổi đèn, `on_led_changed_callback()` gọi **`sl_bt_external_signal(BLE_EXT_SIG_STATE_NOTIFY)`**.
- Task BLE thức dậy, nhảy vào `sl_bt_evt_system_external_signal_id` → `handle_external_signals()` (dòng 243–281) để xử lý Timer hết hạn và gửi `sl_bt_gatt_server_send_notification()` an toàn trong ngữ cảnh task BLE.

> **Ghi chú của tôi (Bài 5):**
> - *Vì sao phải nhả `led_mutex` trước khi gọi callback?* ...................................
> - *3 bit cờ trong `sl_bt_external_signal` gồm những gì?* ..................................

---

## Bài 6: Đồng bộ đầu-cuối với Python GUI ([gui/protocol.py](../gui/protocol.py))

Phía PC dùng thư viện `bleak` để giao tiếp với đúng bộ UUID của firmware:
- Quét tên `EFR32 VoiceLED` hoặc Service UUID `a1b2c3d4-e5f6-4789-9012-3456789abc00`.
- Sau khi kết nối: gọi `start_notify` cho `...abc01` (State) và `...abc02` (Brightness), rồi `read_gatt_char` cả 3 characteristic để đồng bộ giao diện ban đầu.
- Định dạng Timer (`...abc03`): dùng `struct.pack("<BI", action, seconds)` (`<BI` = 1 byte unsigned char + 4 byte unsigned int little-endian = 5 bytes).

> **Ghi chú của tôi (Bài 6):**
> - *Nếu AI nói `"on"` rồi GUI bấm OFF, tại sao AI vẫn biết đèn đã tắt?* ...................

---

## Bảng tra cứu lệnh nhanh (Cheat Sheet)

### 1. Sinh lại code sau khi sửa `.slcp` hoặc `gatt_configuration.btconf`
```powershell
Push-Location firmware
C:\Users\Phong\.silabs\slt\installs\archive\slc-cli-v6.0.25\slc_cli\slc.bat generate `
  -p aiml_soc_voice_control_light_blink_concurrent_efr32_micriumos.slcp `
  -d . --slconf user.slconf -o cmake -tlcn gcc -nocp
Pop-Location
```

### 2. Build firmware bằng CMake GCC
```powershell
$env:PATH = "C:\Users\Phong\.silabs\slt\installs\conan\p\cmakefa35ab0687064\p\bin;C:\Users\Phong\.silabs\slt\installs\conan\p\gcc-a999d2e027337f\p\bin;C:\Users\Phong\.silabs\slt\installs\conan\p\ninja1a38fc85adcf7\p;" + $env:PATH
Push-Location firmware/cmake_gcc
cmake --preset project
cmake --build --preset default_config
Pop-Location
```

### 3. Chạy Python GUI & Unit Test
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r gui\requirements.txt
.\.venv\Scripts\python.exe -m gui.app
.\.venv\Scripts\python.exe -m pytest gui\tests
```

### 4. Đẩy code GitHub đúng tài khoản `Phongjkk`
```powershell
git status -sb
git add -A
git commit -m "Mo ta ngan gon thay doi"
git push origin main
```

---

## Nhật ký ghi chú & Debug thực tế trên kit BRD2608A

| Ngày | Nội dung test (Quảng bá / Read / Write / Notify / Timer / Voice) | Log UART / Quan sát thực tế | Vấn đề & Cách xử lý |
| --- | --- | --- | --- |
| ..../..../2026 | | | |
| ..../..../2026 | | | |
| ..../..../2026 | | | |
