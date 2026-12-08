# Coding convention chung

Rule này là baseline cho code trong repository. Áp dụng cùng AGENT gần nhất và instruction phù hợp trong `.github/instructions/`. Tài liệu Embedded C tham khảo có ví dụ cho nhiều họ MCU; chỉ áp dụng
nguyên tắc, không chép địa chỉ thanh ghi, pin, API HAL, kích thước kiểu hay cấu hình của STM32/AVR/ESP sang EFR32. Nếu rule chung và cấu hình/API thực tế có vẻ mâu thuẫn, dừng lại để xác minh
toolchain, SDK, target và hợp đồng module trước khi chọn cách triển khai.

## Trước khi sửa

- Xác định module, target và cấu hình thực sự được build. Với firmware, đối chiếu `.slcp`,`BUILD_RECORDER_ONLY`, source list và cấu hình MicriumOS; không suy ra target chỉ từ tên workspace.
- Đọc code cùng call site, kiểu dữ liệu, quyền sở hữu buffer và quy ước lỗi đang dùng. Tìm helper/API có sẵn trước khi thêm abstraction hoặc dependency.
- Xác định input không hợp lệ, lỗi API, timeout, buffer đầy, khởi tạo một phần và đường phục hồi.Không biến lỗi thành kết quả thành công giả hoặc fallback im lặng.
- Chỉ sửa file do nhóm quản lý. Với mã sinh tự động, sửa component/cấu hình nguồn rồi regenerate.
- Xác minh compiler, C/C++ standard, optimization flags và thư viện runtime thực tế. Firmware có thể dùng môi trường freestanding; không giả định có đầy đủ POSIX, `printf` hoặc heap như trên PC.

## C và C++ nhúng

### Kiểu, kích thước và biên dữ liệu

- Dùng `uint8_t`, `int16_t`, `uint32_t` hoặc kiểu độ rộng phù hợp khi bit-width là một phần của protocol, thanh ghi, tensor hay buffer. Chọn signedness có chủ đích; không giả định `int` cùng độ rộng giữa các compiler/target.
- Dùng `size_t` cho kích thước/độ dài trong bộ nhớ và `sizeof(object)` khi đo object. Không dùng `sizeof(pointer)` để suy ra kích thước vùng nhớ mà pointer trỏ tới.
- Kiểm tra tràn trước phép tính kích thước như `count * sizeof(element)`, phép cộng offset và phép đổi kiểu narrowing. Dùng hằng số unsigned có hậu tố phù hợp cho mask/địa chỉ.
- Xem xét integer promotions và signed/unsigned conversion trong biểu thức, so sánh và vòng lặp. Giá trị âm đổi sang unsigned có thể thành số rất lớn; biến đếm unsigned giảm từ 0 có thể quay vòng.Chọn kiểu và điều kiện kết thúc để vòng lặp có cận rõ ràng.
- Với phép shift, kiểm tra kiểu unsigned, độ rộng operand và giá trị shift nhỏ hơn số bit của kiểu.Tránh shift giá trị âm hoặc dùng literal signed làm mask ngoài ý muốn. Dùng mask đúng độ rộng register, ví dụ `UINT32_C(1) << position` cho trường 32 bit sau khi đã kiểm tra `position`.
- Mọi API nhận pointer phải có hợp đồng độ dài/null rõ. Kiểm tra length trước khi truy cập; tính cả byte kết thúc `'\0'` khi sao chép chuỗi. Không cắt input rồi giả vờ xử lý thành công.
- Khi truyền mảng vào hàm, truyền kèm length; trong tham số hàm, khai báo kiểu `T array[]` tương đương `T *array`, không giữ kích thước mảng. Dùng helper/macro chuẩn của project như `ARRAY_SIZE` nếu có; chỉ dùng với array thật, không dùng với pointer.
- Duyệt mảng bằng cận `< length`, không `<= length`. Với chuỗi, bảo đảm có chỗ cho `'\0'`; ưu tiên `snprintf` thay `sprintf`/`strcpy` và kiểm tra return value để phát hiện output bị cắt.
- Không cast pointer byte sang pointer kiểu rộng nếu chưa bảo đảm alignment, lifetime và aliasing. Pointer arithmetic chỉ hợp lệ trong phạm vi cùng một object hoặc tới vị trí one-past-the-end.

### Struct, union và ABI

- `sizeof(struct)` có thể lớn hơn tổng kích thước member do padding/alignment. Chỉ sắp xếp member lớn trước member nhỏ để giảm padding khi struct là nội bộ và không bị ràng buộc ABI.
- Không dùng bitfield để định nghĩa layout thanh ghi hoặc wire format đa compiler: thứ tự/packing bitfield phụ thuộc compiler. Dùng mask/shift theo datasheet hoặc contract.
- Không giả định `packed` làm struct portable hoặc luôn an toàn để truy cập. Packed member có thể lệch alignment và gây lỗi/chậm trên MCU; xác minh compiler/target, dùng serialize field rõ ràng cho protocol.
- Khi layout là contract bắt buộc, xác minh `sizeof`, `offsetof`, alignment và endian bằng `_Static_assert`/`static_assert` cùng test/fixture. Assertion kích thước không tự xác nhận endian.
- `union` và pointer cast không phải cách portable để serialize float/integer. Chuyển field sang định dạng byte rõ ràng và chỉ dựa vào representation khi đã ràng buộc compiler/target trong contract.

### Module, macro và trạng thái lỗi

- Giữ symbol/private data ở file scope bằng `static`. Header chỉ khai báo giao diện cần thiết; không định nghĩa biến global trong header. Với C, khai báo global object bằng `extern` trong header và
định nghĩa đúng một lần trong source. Dùng include guard và kiểu API nhất quán với module.
- Macro phải bọc tham số và toàn biểu thức trong ngoặc, không đánh giá đối số nhiều lần. Ưu tiên hàm có kiểu hoặc `static inline` khi cần logic có side effect hoặc kiểm tra tham số.
- Macro nhiều câu lệnh phải có dạng `do { ... } while (0)` để dùng an toàn trong `if/else`. Không truyền biểu thức có side effect vào macro có thể đọc đối số nhiều lần.
- Dùng `#if`/`#ifdef` cho lựa chọn cấu hình compile-time có chủ đích. Giữ lựa chọn board/target ở cấu hình tập trung; không rải các cờ board không liên quan trong logic nghiệp vụ.
- Kiểm tra giá trị trả về của SDK, driver, parser, I/O và allocator theo hợp đồng của từng API. Chuyển lỗi lên caller hoặc xử lý tại chỗ với thông báo/cleanup phù hợp; không bỏ qua trạng thái lỗi.
- Chỉ dùng assertion cho invariant mà chương trình không thể tiếp tục an toàn khi vi phạm. Với lỗi runtime có thể xảy ra, xác định hành vi phục hồi, cleanup và trạng thái đầu ra rõ ràng.
- Không dùng số “ma thuật” cho kích thước, timeout, bit hoặc giới hạn. Đặt tên hằng số, ghi đơn vị trong tên hoặc kiểu khi đơn vị có thể gây nhầm lẫn.
- Bật và xử lý warning của compiler theo khả năng toolchain (ít nhất `-Wall -Wextra`; cân nhắc `-Wconversion`). Không tắt warning mới chỉ để build xanh; kiểm tra warning signedness, conversion,unused và format string ở đúng target compiler.
- Đặt `const` cho input pointer mà hàm không sửa. Dùng `static` mặc định cho function/data nội bộ;header chỉ công bố API cần thiết. Với C++, tuân theo quy ước dự án về inline/constexpr và ODR cho global object.
- Kiểm tra callback/function pointer khác `NULL` trước khi gọi khi null là trạng thái hợp lệ; xác định rõ ai đăng ký callback và lifetime của context đi kèm.

### Thanh ghi và phép toán bit

- Ưu tiên API/component Silicon Labs đã có thay vì tự ánh xạ địa chỉ thanh ghi. Địa chỉ trong tài liệu ví dụ của MCU khác không áp dụng cho EFR32; tra reference manual của đúng part nếu cần thao tác mức thanh ghi.
- Dùng `_Pos`/`_Msk` hoặc tên mask có đơn vị rõ. Khi ghi field nhiều bit, xóa field cũ bằng đúng mask rồi chèn giá trị đã mask; xác minh giá trị nằm trong phạm vi field.
- Không mặc định phép `REG |= mask` an toàn cho mọi register. Kiểm tra semantics write-one-to-clear, read-to-clear, write-only, hardware-updated và read-modify-write race; dùng set/clear register hoặc API atomic của SDK khi được cung cấp.
- Không ghi trực tiếp register reserved bit hoặc thay đổi thứ tự enable/disable clock/peripheral nếu chưa theo tài liệu và trình tự khởi tạo của SDK.

## ISR, đồng bộ và quyền sở hữu dữ liệu

- Giữ ISR ngắn và có thời gian chạy giới hạn: xác nhận/clear nguồn ngắt theo yêu cầu driver, chụp dữ liệu tối thiểu, ghi nhận event rồi đánh thức task xử lý. Không block, delay, cấp phát động, log kéo dài, xử lý chuỗi/float nặng, gọi hàm non-reentrant hoặc gọi API không được tài liệu hóa là ISR-safe.
- Xóa/acknowledge nguồn ngắt theo đúng semantics ngoại vi; nếu không, ISR có thể chạy lặp. Không dùng trình tự clear cờ từ ví dụ MCU khác nếu register của target có semantics khác.
- Trước khi chia sẻ state, liệt kê producer, consumer, thứ tự truy cập, phạm vi lifetime, atomicity cần thiết và hành vi khi buffer/queue đầy. Mọi đường ghi và đọc phải tuân theo cùng một protocol.
- `volatile` chỉ buộc compiler thực hiện các access quan sát được khi phù hợp, ví dụ register memory-mapped. Nó không làm read-modify-write atomic, không khóa dữ liệu và không đảm bảo memory
ordering giữa task/ISR.
- Dùng atomic/critical section/lock phù hợp với MCU, compiler và RTOS. Bảo vệ toàn bộ invariant chứ không chỉ một field; giữ vùng khóa ngắn, không gọi I/O hoặc chờ trong vùng khóa.
- Nếu tạm tắt interrupt để bảo vệ state, lưu và khôi phục trạng thái mask trước đó bằng primitive được SDK/RTOS cung cấp; không gọi enable interrupt vô điều kiện nếu trước đó interrupt đã bị mask.
- Ring buffer chỉ dùng lock-free khi chứng minh đúng single-producer/single-consumer, atomicity của index, thứ tự memory và cách xử lý wrap/full/empty trên target. Nếu chưa chứng minh, dùng primitive đồng bộ đã có và kiểm thử biên. Nếu dùng head/tail equality để phân biệt full/empty, quy định rõ phần tử dự phòng và báo overflow thay vì ghi đè im lặng.
- Với DMA, xác định rõ bên sở hữu từng buffer trong các trạng thái idle/in-flight/completed; không đọc, ghi đè hoặc giải phóng buffer trước callback/event báo hoàn tất.
- Không dùng API `...FromISR` của FreeRTOS trong project MicriumOS. API gọi từ ISR phải đúng kernel, port, mức ưu tiên ngắt và wrapper của SDK.
- Mọi vòng polling trạng thái phần cứng phải có timeout, điều kiện thoát và xử lý timeout rõ; không chờ vô hạn. Nếu project cấu hình watchdog, chỉ feed khi các tiến trình cần giám sát còn hoạt động,không feed vô điều kiện bên trong vòng chờ có thể bị kẹt.

## MicriumOS trong project

### Task, stack và lỗi API

- Firmware dùng MicriumOS. Không thay bằng FreeRTOS; kiểm tra header đã resolve, version SDK/RTOS, cấu hình SLC và driver wrapper trước khi thêm hoặc đổi API.
- TCB, `CPU_STK`, argument và object task dùng phải sống lâu hơn task. Stack size của Micrium tính theo số phần tử `CPU_STK`, không mặc định là byte; quy đổi byte bằng `count * sizeof(CPU_STK)` khi
  cần tính RAM.
- Task entry thường chạy vòng đời dài và không return bình thường. Nếu task cần dừng, xác định rõ signal dừng, cleanup và API lifecycle; không để task thoát ngoài hợp đồng.
- Kiểm tra `RTOS_ERR` sau `OSTaskCreate()` và mọi API có thể lỗi. Với project hiện tại, mẫu kiểm tra là `RTOS_ERR_CODE_GET(err)`; dùng `EFM_ASSERT` cho invariant theo convention hiện có, còn lỗi runtime
  cần recovery/report nếu firmware phải tiếp tục an toàn.
- Nếu dùng `OSTaskStkChk()`, xác minh cấu hình bật `OS_OPT_TASK_STK_CHK`; kiểm tra watermark trên build/target phù hợp. Không chọn stack size chỉ bằng cách copy một ví dụ khác.
- Chọn priority theo deadline và thời gian block. Task không có việc nên pend/delay/event; tránh busy loop làm task khác đói CPU hoặc phá thời gian đáp ứng.
- Phân biệt lỗi tạo task/object với lỗi runtime sau khi task chạy. Nếu API có thể trả timeout, unavailable hoặc invalid state, xử lý theo mã lỗi cụ thể; không chỉ kiểm tra lỗi ở bước create.

### Thời gian, timer và đồng bộ

- `OSTimeDly()` tính theo tick. Độ phân giải của `OSTimeDlyHMSM()` phụ thuộc tick rate cấu hình và thời gian yêu cầu có thể được làm tròn theo tick; xác minh tick và đơn vị trước khi cam kết timing.
- Với chu kỳ đều, ưu tiên semantics periodic phù hợp (ví dụ `OS_OPT_TIME_PERIODIC`) thay vì lặp delay tương đối nếu cần hạn chế drift. Đánh giá thời gian thực thi, deadline, overrun và hành vi khi task chạy trễ; không giả định periodic tự giải quyết deadline miss.
- Software timer callback chạy trong Timer Task. Giữ callback ngắn, không block và không làm chậm callback khác; chuyển công việc dài sang task riêng.
- Dùng mutex cho mutual exclusion giữa task và giữ đúng ownership/lock order. Dùng semaphore cho event/counting khi semantics phù hợp; không thay mutex bằng semaphore máy móc.
- Message queue của Micrium chuyển pointer tới message, không mặc nhiên copy payload. Thỏa thuận rõ ai sở hữu buffer trước/sau post, thời điểm consumer xong, xử lý post thất bại/queue đầy và lifetime.Không post pointer tới biến stack nếu consumer có thể dùng sau khi hàm gửi kết thúc.
- Pend/block phải có đường post/resume tương ứng, timeout và xử lý lỗi. Không giữ mutex khi chờ một event có thể cần task khác để giải phóng mutex.
- Scheduler lock chỉ ngăn scheduler chuyển task; nó không bảo vệ state dùng chung với ISR. Manual Micrium đánh dấu một số critical-section API cũ là deprecated; chọn primitive CORE/EMLIB hoặc SDK được target tài liệu hóa.
- Chỉ thêm `OSIntEnter()`/`OSIntExit()` khi xác nhận vector/callback chưa được SDK/port quản lý nesting.Không gọi lặp hoặc bỏ sót khi wrapper đã làm việc đó.

## RAM, stack và lifetime

- Ưu tiên object tĩnh cho TCB, stack, buffer có kích thước/lifetime cố định; tránh cấp phát động không cần thiết. Nếu phải cấp phát động, xác định allocator, giới hạn, fragmentation, xử lý thất bại và nơi giải phóng trước khi triển khai.
- Không cấp phát trong ISR. Không đặt tensor, packet lớn hoặc buffer capture trên stack nếu chưa chứng minh stack budget của từng task.
- Tính tổng RAM trên đúng part/build: `.data`, `.bss`, heap, mọi task stack, TCB, DMA/audio buffer,model/tensor arena và margin cho call depth/đường lỗi.
- Khi tăng stack hoặc buffer, cập nhật hằng số/cấu hình nguồn, kiểm tra build đúng target và đo watermark/high-water nếu công cụ hỗ trợ. Không sửa trực tiếp file sinh tự động.
- Xem linker `.map` và report kích thước sau build để tìm module tiêu thụ RAM/Flash. `.text` và`.rodata` thường ở Flash; `.data` có initializer trong Flash nhưng chiếm RAM khi chạy; `.bss`,stack và heap chiếm RAM. Vị trí thực tế do linker script/cấu hình target quyết định.
- `const` không đảm bảo object nằm trong Flash trên mọi target. Xác minh section/linker map trước khi kết luận đã tiết kiệm RAM; dùng storage qualifier/attribute chỉ theo compiler và SDK hiện hành.
- Không giả định `float`, `double` hoặc `printf("%f")` có chi phí/khả năng giống PC. Kiểm tra FPU, compiler flags và thư viện C đã link; tránh kéo formatter nặng vào firmware nếu không cần.

## Python, dữ liệu và model trên PC

- Trước khi đổi pipeline, đọc `training_pc/config/training_input_contract.json`, metadata model và README của tool/dataset liên quan. Giữ thống nhất sample rate, số mẫu, frontend, window/stride, feature shape, dtype, normalization và label order.
- Giữ provenance, manifest và checksum đồng bộ. Không ghi đè dataset đã xử lý; xuất sang thư mục mới và chỉ cập nhật mặc định sau khi output được validate.
- Split theo đơn vị dữ liệu phù hợp để tránh cùng nguồn/biến thể của một mẫu rơi vào cả train và evaluation. Giữ oversampling trong phạm vi train; không dùng evaluation để fit preprocessing.
- Dùng Silicon Labs production frontend hiện có. Nếu đổi implementation hoặc version, so sánh feature trên cùng fixture/audio và đặt ngưỡng parity rõ trước khi coi là tương thích.
- Validate số lượng mẫu, nhãn, shape, dtype, giá trị NaN/Inf, split, normalization, WAV nguồn và checksum. Không chỉ dựa vào việc script chạy hết hoặc file được tạo.
- Kết quả train/evaluate/export trên PC không xác nhận inference trên MCU. Báo riêng từng mức: test host, build firmware, nạp/chạy board và parity feature/model.

## Xác minh và báo cáo

- Chọn test/build hẹp nhất bao phủ thay đổi; thêm test cho behavior/edge case mới, không viết test chỉ để xác nhận một constant hoặc hành vi của framework.
- Với firmware, ghi rõ project/target và cấu hình build. Build thành công chỉ xác nhận compile/link, không chứng minh timing, RAM thực tế hoặc hành vi board.
- Với thay đổi dữ liệu/model, ghi rõ input, contract/metadata, command, output mới và validator đã chạy. Không suy diễn độ chính xác hoặc parity từ một bước kiểm tra không đo điều đó.
- Cập nhật tài liệu cùng module khi thay đổi contract, API, cấu hình, nhãn, shape hoặc quy trình vận hành.
- Với C/C++, chạy build bằng toolchain và warning flags của target. Kiểm tra file `.map`, section size và cảnh báo mới nếu thay đổi có thể ảnh hưởng RAM, Flash hoặc stack.
- Với protocol/register layout, kiểm tra byte order, kích thước, alignment và boundary bằng test độc lập hoặc static assertion; không xem compile thành công là xác nhận layout runtime.

## Tài liệu tham khảo

- [Embedded C cho MCU IoT – Training 2 tiếng](../firmware/tailieu/Embedded%20C%20cho%20MCU%20IoT%20%E2%80%93%20Training%202%20tie%CC%82%CC%81ng.html):tài liệu nền về kiểu dữ liệu, macro, mảng, struct, bit operations, pointer, ISR, memory map và checklist firmware. Ví dụ trong tài liệu là minh họa cho nhiều MCU; xác minh lại theo EFR32/SDK.
- [Micrium manual](../firmware/tailieu/micrium.pdf): tra API và semantics khi sửa task, ISR, queue, semaphore, mutex, timer, delay, stack hoặc cấu hình MicriumOS. Luôn đối chiếu với SDK/RTOS đã resolve và driver wrapper của target.
