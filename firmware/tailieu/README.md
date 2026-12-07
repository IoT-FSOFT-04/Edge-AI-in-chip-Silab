# Tài liệu tham khảo

Các ghi chú ở đây được rút ra từ hai slide HTML người dùng cung cấp:

- **Embedded C cho MCU IoT – Từ cơ bản đến nâng cao**: kiểu dữ liệu,
  preprocessor, mảng/buffer, struct, thao tác bit/thanh ghi, con trỏ,
  `volatile`/`const`/`static`/`extern`, callback/state machine, ISR, đồng bộ và
  bộ nhớ.
- **FreeRTOS trên chip Silicon Labs**: task/scheduler, queue, semaphore/mutex,
  notification/event group, ISR, timer, stack, low power và debug trên EFR32.

Hai file HTML nguồn vẫn ở vị trí cá nhân trên máy người dùng; chúng không được
copy vào repository. Các trang Markdown dưới đây là ghi chú kỹ thuật để cả nhóm
và coding agent tra cứu. Chúng không thay thế tài liệu chính thức của compiler,
MCU, Silicon Labs SDK, RTOS hoặc project đã chọn.

## Ghi chú

- [Embedded C cho MCU IoT](embedded-c-for-mcu-iot.md): nguyên tắc C an toàn cho
  firmware và các lưu ý đặc biệt về ISR/bộ nhớ.
- [FreeRTOS trên EFR32](freertos-on-efr32.md): thuật ngữ và cách chọn primitive
  FreeRTOS; chỉ áp dụng cho target thực sự dùng FreeRTOS.

## Phạm vi trong repository này

Project hiện dùng **MicriumOS**, không phải FreeRTOS. Vì vậy, nguyên tắc C,
buffer, ISR và quản lý tài nguyên có thể áp dụng sau khi kiểm tra API SDK; các
ví dụ `xTask*`, `xQueue*`, `xSemaphore*`, `...FromISR` và `vTask*` không phải
API thay thế cho MicriumOS. Kiểm tra cấu hình target và component đang được
build trước khi dùng ghi chú RTOS.
