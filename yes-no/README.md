# YES/NO trên xG26 BRD2608A

Bản độc lập dùng mic trên kit, CPU CMSIS-NN và GUI serial Windows. YES bật LED0, NO tắt LED0. Bản này không chạy dịch vụ BLE của firmware chính.

## Chạy nhanh trên Windows

1. Tải ZIP của nhánh feature/xg26-yes-no và giải nén. Cài Simplicity Commander cùng driver J-Link. Đặt commander.exe trong PATH nếu cài ngoài vị trí mặc định của Simplicity Studio.
2. Chỉ kết nối một kit EFR32MG26B510F3200IM68 bằng USB dữ liệu. Đóng các terminal đang giữ cổng COM. Lưu firmware cũ nếu cần khôi phục.
3. Mở RUN_YES_NO.cmd trong thư mục này. Phím 2 ghi đè firmware bằng yes_no.s37 đi kèm rồi mở GUI. Phím 1 chỉ mở GUI nếu đã nạp. Nếu Windows chặn script tải về, kiểm tra mã nguồn và bỏ chặn file PS1 trong Properties theo quy định máy.
4. Chọn cổng J-Link trong Device Manager, bấm Connect (115200 baud). Đợi khoảng 3 giây sau reset. Nói YES rồi NO cách nhau 3 giây. Xem dòng Heard và LED0. Có thể reset kit khi GUI đang kết nối để xem log khởi động.

## Mô hình và giới hạn

Google [Micro Speech](https://github.com/tensorflow/tflite-micro/tree/main/tensorflow/lite/micro/examples/micro_speech) INT8, micro_speech_quantized.tflite (18 800 byte). Script kiểm SHA-256 trước khi build. Đầu vào [1,1960] gồm 49 hàng × 40 dải. scores theo thứ tự silence, unknown, yes, no. Hai kết quả liên tiếp cùng nhãn đủ điểm, khoảng cách giữa hai lệnh tối thiểu 800 ms.

Đây là bản đo thử. Invoke khoảng 53,7 ms trên kit thử nghiệm. Trong lượt đo mic, YES chưa đứng đầu lần nào. Tốc độ mẫu suy ra từ log khoảng 15,23 kHz so với mục tiêu 16 kHz. Chưa xác định nguyên nhân. Không dùng số lần Heard để suy ra độ chính xác khi thiếu nhãn.

## Build lại cho người phát triển

Script liên kết lại các object có sẵn của bản nền Voice Control Light MicriumOS BRD2608A (GCC, cấu hình base, CMake Ninja Multi-Config). Cần build bản nền trước, có CMakeFiles/impl-base.ninja và voice_control_light.cc.obj. Bản đã thử dùng dự án nền riêng trước tích hợp BLE. Chưa xác minh khả năng liên kết trực tiếp với firmware BLE hiện tại. Chạy nhanh phía trên không cần bản nền, Python hay SDK.

Trong PowerShell tại thư mục này, chỉnh các đường dẫn ví dụ theo máy.

~~~powershell
$env:YESNO_BUILD = 'C:\project\cmake_gcc\build'
$env:YESNO_SDK = 'C:\packages\aiml\p'
$env:YESNO_GCC = 'C:\tools\bin\arm-none-eabi-gcc.exe'
python build_yes_no.py --profile
commander flash profile_build\yes_no.s37 --device EFR32MG26B510F3200IM68
.\RUN_YES_NO.cmd
~~~

Chọn 1 sau khi nạp bản tự build. Phím 2 luôn nạp bản đi kèm. YESNO_SDK phải chứa compiled_model và third_party. Script tạo bản sao graph cục bộ để bỏ callback phụ thuộc wrapper Silicon Labs. Tùy chọn --self-test cần tự cung cấp yes_1000ms.wav và no_1000ms.wav mono PCM16 16 kHz dài đúng 1 giây.
