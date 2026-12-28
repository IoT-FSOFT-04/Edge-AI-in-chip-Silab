# YES/NO và BLE trên xG26 BRD2608A

## Chạy trên Windows

Từ thư mục gốc repo, cài thư viện GUI một lần nếu máy chưa có môi trường Python.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r gui\requirements.txt
~~~

Cài Simplicity Commander và driver J-Link. Kết nối duy nhất một kit BRD2608A (EFR32MG26B510F3200IM68) bằng cáp USB dữ liệu. Bật Bluetooth trên laptop. Khi nạp, ứng dụng cũ trên kit sẽ bị thay thế.

~~~powershell
.\yes-no\RUN_YES_NO.cmd
~~~

| Phím | Thao tác |
|---|---|
| 1 | Mở GUI BLE khi kit đã có bản tích hợp |
| 2 | Nạp yes-no/yes_no.s37 đi kèm rồi mở GUI BLE |
| 3 | Build từ source, không nạp |
| 4 | Build, nạp profile_build/yes_no.s37 rồi mở GUI BLE |
| 5 | Theo dõi điểm, thời gian và lệnh Heard qua cổng serial J-Link 115200, tùy chọn |
| 6 | Thoát |

Trong GUI chọn **BLE thật**, quét và kết nối **EFR32 VoiceLED**. Không cần chọn COM để sử dụng BLE. Đợi mic khởi động khoảng 3 giây. Nói từng từ cách nhau khoảng 2 giây.

## Kiểm tra đồng bộ theo đặc tả nhóm

1. Đặt độ sáng 30% khi đèn tắt. Nói YES để bật ở 30%, NO để tắt. GUI nhận LED State 01 rồi 00.
2. Nói YES, bấm tắt trong GUI, nói YES lại sau thời gian chống lặp. Đèn phải bật lại ở 30%.
3. Đặt hẹn tắt sau 10 giây. GUI phải nhận trạng thái tắt khi hết giờ. Nói YES lần nữa để kiểm tra độ sáng lưu trước đó.

Task MicriumOS trong [yes_no.cc](yes_no.cc) gọi [apply_voice_command](voice_led.h) khi nhận lệnh hợp lệ. Hàm này đọc led_get_state() và chỉ gọi led_set_state() khi cần đổi trạng thái. [led_control.c](../firmware/led_control.c) giữ độ sáng, quản lý PWM và gọi callback sau khi nhả mutex. [ble_led_service.c](../firmware/ble_led_service.c) dùng external signal để gửi Notify trong task BLE. GUI và timer cũng đi qua led_control.

GATT giữ nguyên State, Brightness và Timer theo [đặc tả](../output/pdf/AI_BLE_GUI_Sync_Spec.pdf). GUI suy ra YES/NO từ thay đổi trạng thái bên ngoài sau khi lọc thao tác GUI và timer. Không có characteristic gửi nhãn trực tiếp. Một lệnh cùng trạng thái không tạo thêm Notify. Xem dòng Heard qua serial để xác nhận từ thực tế.

## Build và kiểm thử

Build bằng Python 3.12, CMake 3.25+, Ninja, Arm GCC 14.2.1 và gói Silicon Labs tương ứng firmware/pkg.lock (Simplicity SDK 2026.6.2). Script dùng thông tin target từ firmware/cmake_gcc, tạo cấu hình riêng trong thư mục build và biên dịch các file BLE hiện tại. Không cần object từ dự án cũ. Có thể đặt SLT_INSTALLS, YESNO_SDK (thư mục chứa compiled_model), YESNO_GCC (file arm-none-eabi-gcc.exe) và NINJA_EXE_PATH nếu công cụ nằm ngoài vị trí mặc định.

~~~powershell
.\.venv\Scripts\python.exe yes-no\build_yes_no.py --profile
.\.venv\Scripts\python.exe -m pytest -q gui/tests
.\.venv\Scripts\python.exe yes-no\check_voice_led.py
~~~

Kiểm thử cuối cần GCC chạy trên PC và mô phỏng PWM, mutex. Kiểm thử này không đo radio BLE, độ trễ hoặc độ chính xác nhận dạng trên kit.

Bản tích hợp dùng [Google Micro Speech](https://github.com/tensorflow/tflite-micro/tree/main/tensorflow/lite/micro/examples/micro_speech) INT8, 18 800 byte. Input [1,1960] gồm 49 hàng × 40 dải. Thứ tự điểm là silence, unknown, YES, NO. CPU chạy CMSIS-NN, arena 32 KiB. Script kiểm SHA-256 model, thay task ON/OFF và kernel MVP trong cấu hình build riêng, bỏ callback của wrapper trên bản sao graph rồi kiểm tra model và dấu hiệu BLE trong binary. Build mặc định trực tiếp từ Studio vẫn chọn ON/OFF. Dùng mục 2 hoặc 4 để nạp YES/NO.

Tùy chọn --self-test cần yes_1000ms.wav và no_1000ms.wav mono PCM16 16 kHz dài 1 giây trong yes-no. Lượt đo mic trước tích hợp cho thấy YES có điểm thấp. Việc đồng bộ BLE giữ nguyên ngưỡng và tiền xử lý, cần đo lại khả năng nhận diện trên phần cứng.
