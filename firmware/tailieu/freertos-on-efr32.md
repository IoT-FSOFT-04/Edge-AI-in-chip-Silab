# FreeRTOS trên EFR32

Ghi chú thuật ngữ và thực hành được rút ra từ slide **“FreeRTOS trên chip
Silicon Labs”** người dùng cung cấp. Đây không phải xác nhận rằng repository
này dùng FreeRTOS.

## Cảnh báo về RTOS của project

Firmware hiện tại khai báo **MicriumOS** trong project SLC và dùng API MicriumOS
như `OSTaskCreate`, `OSTimeDlyHMSM` và `RTOS_ERR`. Không dùng ví dụ `xTask*`,
`vTask*`, `xQueue*`, `xSemaphore*` hoặc `...FromISR` trong ứng dụng này trừ khi
project/target được chuyển đổi rõ ràng sang FreeRTOS và cấu hình build đã xác
nhận. Các RTOS có khái niệm tương tự nhưng API, đơn vị cấu hình, scheduler,
quy tắc ISR và tích hợp power có thể khác.

## Khái niệm và chọn primitive

- **Task**: luồng công việc có stack và trạng thái riêng, được scheduler cho
  chạy. Thiết kế task để chờ event/dữ liệu hoặc delay khi idle; vòng lặp bận có
  thể chiếm CPU, gây starvation và làm tăng điện năng. Theo API FreeRTOS, task
  entry không được return; kết thúc task theo cơ chế kernel.
- **Scheduler/priority**: task ưu tiên cao có thể chiếm CPU khi sẵn sàng.
  Priority cần phản ánh deadline/phân tích hệ thống; task ưu tiên cao không
  block/yield có thể làm task khác không chạy. Không xem priority là thay thế
  cho thiết kế latency.
- **Queue**: truyền bản sao item có kích thước đã định giữa task/ISR và task.
  Dùng khi cần giữ thứ tự/nhiều item; với giá trị mới nhất duy nhất, cân nhắc
  queue một phần tử/overwrite nếu API hỗ trợ. Luôn xử lý queue full/empty và
  timeout.
- **Mutex**: bảo vệ tài nguyên dùng chung giữa task, với ownership và thường có
  priority inheritance tùy kernel. Giữ lock ngắn, tránh chờ I/O hoặc gọi code
  có thể block khi đang giữ lock; xác định thứ tự lấy nhiều lock để tránh
  deadlock.
- **Binary/counting semaphore**: báo hiệu hoặc đếm event/tài nguyên. Không dùng
  semaphore thay mutex chỉ vì cả hai có thao tác take/give.
- **Task notification**: tín hiệu gọn cho một task khi cần thông báo one-to-one
  và semantics notification của kernel phù hợp.
- **Event group**: biểu diễn/đợi nhiều bit sự kiện khi cần phối hợp nhiều điều
  kiện; không dùng nếu queue/notification đơn giản hơn.
- **Software timer**: callback thường chạy trong context task dịch vụ timer,
  không phải ISR; callback phải ngắn và không block để không làm trễ timer
  khác.

## ISR với FreeRTOS

- Giữ ISR ngắn và chuyển xử lý chính sang task bằng queue/semaphore/notification
  hoặc cơ chế đã chọn.
- Chỉ gọi biến thể `...FromISR` được FreeRTOS cho phép từ ISR; không gọi API có
  khả năng block. Thực hiện yield-from-ISR theo đúng port/API khi cần đánh thức
  task ưu tiên cao hơn.
- Độ ưu tiên ngắt phần cứng và ngưỡng gọi syscall phụ thuộc port/configuration
  FreeRTOS trên MCU. Xác minh `configMAX_SYSCALL_INTERRUPT_PRIORITY` và quy ước
  giá trị priority của Cortex-M trong port/SDK thực tế; không suy ra từ một
  ví dụ.

## Bộ nhớ và low power

- Mỗi task cần stack riêng; queue, mutex, timer và TCB cũng tiêu thụ RAM. Tính
  ngân sách tổng thể và kiểm tra lỗi tạo object.
- Không nhầm đơn vị stack giữa API: native FreeRTOS thường nhận độ sâu stack
  theo `StackType_t` words, trong khi CMSIS-RTOS2 `stack_size` là byte. Xác
  minh tài liệu phiên bản/port đang build trước khi chuyển giá trị.
- Bật/kiểm tra stack overflow hook và dùng high-water mark nếu port hỗ trợ;
  dành headroom cho đường chạy sâu nhất, log và xử lý lỗi.
- Trên EFR32, low-power phải phối hợp kernel tickless/idle, wake source và
  Silicon Labs Power Manager. Task polling hoặc yêu cầu energy mode bị giữ có
  thể ngăn chip ngủ sâu. Thêm/bỏ energy requirement cân bằng theo đúng API và
  vòng đời thao tác; không gọi trực tiếp sleep sâu nếu SDK Power Manager đang
  sở hữu quyết định đó.

## Checklist trước khi áp dụng

1. Xác nhận target thực sự build FreeRTOS, đúng port/SDK/version và đúng API
   layer (native hay CMSIS).
2. Xác minh ISR priority, API FromISR, đơn vị stack, timer callback context và
   power-management integration từ cấu hình/header/tài liệu đã resolve.
3. Nếu target là MicriumOS, chuyển khái niệm sang API MicriumOS bằng tài liệu
   tương ứng; không chuyển nguyên code ví dụ FreeRTOS.
4. Kiểm thử scheduling, timeout, lỗi cấp phát, stack margin và energy behavior
   trên target dự kiến; ghi rõ điều gì chưa kiểm chứng trên hardware.
