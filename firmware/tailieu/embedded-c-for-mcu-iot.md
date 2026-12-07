# Embedded C cho MCU IoT

Ghi chú kỹ thuật được chắt lọc từ tài liệu **“Embedded C cho MCU IoT – Từ cơ
bản đến nâng cao”** người dùng cung cấp. Dùng như checklist khi đọc/sửa C cho
MCU; quyết định cuối phải theo chuẩn C/toolchain, reference manual và SDK của
target.

## Kiểu dữ liệu và biểu diễn

- Với dữ liệu có kích thước/bit-width thuộc giao thức, thanh ghi hoặc buffer,
  ưu tiên kiểu có độ rộng tường minh như `uint8_t`, `int16_t`, `uint32_t` từ
  `<stdint.h>`. Chọn kiểu có dấu/không dấu có chủ đích.
- Kiểm tra miền giá trị, phép chuyển kiểu, phép toán có dấu và nguy cơ tràn.
  Dùng hậu tố hằng số phù hợp (`U`, `UL`) cho mask/địa chỉ; không giả định
  `int` có cùng độ rộng trên mọi toolchain.
- Dùng `sizeof(object)` khi tính kích thước buffer/object; tránh lặp lại con số
  byte có thể sai khi kiểu thay đổi.

## Mảng, chuỗi, macro và module

- Mảng C không tự kiểm tra biên. Truyền độ dài cùng con trỏ, kiểm tra giới hạn
  trước khi đọc/ghi, và dành chỗ cho byte kết thúc `'\0'` của chuỗi.
- Không để macro biểu thức đánh giá đối số nhiều lần hoặc sai thứ tự ưu tiên.
  Ưu tiên hàm `static inline` có kiểu khi phù hợp; nếu dùng macro, bọc từng
  tham số và toàn biểu thức trong ngoặc.
- Dùng tên có nghĩa cho trạng thái, bit-mask và hằng số thay vì số “ma thuật”.
  Với thao tác bit, xác nhận độ rộng kiểu và vị trí bit trước khi shift.
- Giữ symbol nội bộ ở file scope bằng `static`; chỉ khai báo `extern` qua header
  khi symbol thực sự là giao diện giữa các module. Không đặt định nghĩa biến
  toàn cục trong header.

## `volatile` không phải cơ chế đồng bộ

- `volatile` dành cho object có thể đổi ngoài luồng thực thi C hiện tại, ví dụ
  thanh ghi memory-mapped hoặc cờ được cập nhật bởi ISR, khi quy tắc target/API
  yêu cầu compiler phải thực hiện các truy cập quan sát được.
- `volatile` **không** làm thao tác read-modify-write atomic, không bảo vệ
  critical section, không thay mutex/queue/atomic operation và không tự tạo
  memory ordering an toàn giữa task hoặc lõi.
- Chỉ đánh dấu `volatile` theo đúng mô hình truy cập. Không dùng nó như cách
  chữa race condition; xác định ai đọc/ghi object và chọn primitive đồng bộ
  phù hợp với MCU/RTOS.
- Khi sửa nhiều field dùng chung, `counter++`, hoặc dữ liệu rộng hơn atomic
  access của target, phân tích tính atomicity và tính nhất quán; dùng critical
  section/primitive SDK phù hợp, giữ vùng khóa ngắn và khôi phục trạng thái
  interrupt/kernel đúng cách.

## ISR và truyền dữ liệu

- ISR nên ngắn, có thời gian thực thi giới hạn và không chờ. Xử lý phần cứng
  tối thiểu cần thiết (ví dụ xác nhận/clear cờ theo yêu cầu ngoại vi), ghi nhận
  dữ liệu/sự kiện vào buffer hoặc trạng thái đã thiết kế trước, rồi đánh thức
  worker/task để xử lý nặng.
- Tránh delay/blocking, cấp phát động, I/O/log kéo dài và xử lý không có bound
  trong ISR. Chỉ gọi API được tài liệu SDK/RTOS cho phép trong ngữ cảnh ngắt.
- Buffer giữa ISR và consumer cần quy định rõ producer/consumer, dung lượng,
  hành vi khi đầy, thứ tự memory và cách đồng bộ. Ring buffer một producer/một
  consumer chỉ an toàn nếu đúng điều kiện single-producer/single-consumer và
  truy cập chỉ số được bảo vệ phù hợp.
- Không giả định `volatile` cho `head`/`tail` tự làm ring buffer an toàn trên
  mọi compiler/MCU; kiểm tra atomicity, barrier và quy tắc đồng bộ của target.
- Trong RTOS, áp dụng deferred processing theo đúng API và quy tắc ưu tiên ngắt
  của kernel đang dùng; không bê nguyên API FromISR của FreeRTOS sang MicriumOS.

## RAM, stack và thời gian sống

- Ưu tiên cấp phát tĩnh/được cấp trước cho dữ liệu cần dung lượng xác định và
  vòng đời dài. Chỉ dùng cấp phát động khi có yêu cầu, chính sách allocator rõ
  ràng và xử lý thất bại/fragmentation được kiểm soát.
- Không đặt buffer lớn trên stack task/ISR nếu chưa kiểm tra budget. Tính cả
  call depth, local variables, context và đường chạy lỗi; đo high-water mark/
  stack margin bằng công cụ RTOS nếu có.
- Kiểm tra kết quả tạo task/queue/object và mọi API cấp phát; trạng thái thất
  bại phải được xử lý rõ ràng, không tiếp tục với object null.
- Dùng linker map và công cụ kích thước của toolchain để xem Flash/RAM thực tế.
  Nhớ phân biệt `.data` (chiếm Flash image và RAM lúc chạy), `.bss`, heap và
  stack.
- Trước khi tăng buffer/task stack, kiểm tra tổng RAM của đúng part/target và
  cấu hình build; không dựa vào con số của board hoặc ví dụ khác.

## Cách áp dụng vào repository

- Dùng đúng driver/component và kiểu cấu hình đã chọn trong `.slcp`; không ghi
  trực tiếp thanh ghi hay tự thay SDK driver khi đã có API phù hợp.
- Giữ callback ngắn, kiểm tra trạng thái trả về và bounds trước khi copy buffer.
- Với thay đổi ảnh hưởng thời gian thực, RAM hoặc ISR, nêu giả định và cách xác
  minh; compile thành công chưa chứng minh hành vi trên board.
