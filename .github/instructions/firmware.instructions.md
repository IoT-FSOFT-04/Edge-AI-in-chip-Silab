---
applyTo: "firmware/**/*.{c,h,cc,cpp,hpp}"
---

# Quy ước firmware

- Firmware hiện giữ project inference gốc; CMake GCC mặc định build project này. Trước khi đổi hành vi runtime, kiểm tra `.slcp` và CMake đang dùng.
- Không sửa trực tiếp `firmware/**/autogen/**`. Hãy chỉnh project hoặc cấu hình nguồn rồi regenerate theo quy trình Silicon Labs.
- Tái sử dụng board, microphone, DMA, RTOS và peripheral đã chọn. Không thay driver SDK hoặc đổi pin/clock của board nếu chưa có yêu cầu và bằng chứng phần cứng.
- Khai báo interface C/C++ rõ ràng, kiểm tra trạng thái trả về từ SDK và theo cách đặt tên/định dạng của file lân cận.
- Trước khi đọc hoặc sửa source code, dùng CodeGraph MCP để tìm symbol, call graph và source liên quan. Nếu index thiếu hoặc kết quả bị lược, bổ sung bằng tìm kiếm và đọc file trực tiếp.
- Xác minh code C cấp thấp, ISR, buffer và bộ nhớ theo compiler, MCU và SDK thực tế.
- Firmware hiện dùng MicriumOS. Khi sửa task, ISR, synchronization, timer, delay hoặc stack, tra `firmware/tailieu/micrium.pdf` khi cần; không thay MicriumOS bằng FreeRTOS.
- Đọc `AGENTS.md` và `firmware/AGENTS.md` trước khi sửa. Nếu task khớp skill trong `skills/` hoặc môi trường, đọc/nạp skill đó; không dùng skill không liên quan.
- Khi tích hợp model được cung cấp, đối chiếu shape/dtype input-output, quantization, frontend, thứ tự nhãn và ngân sách RAM với metadata triển khai.
- Build đúng target cần kiểm tra. Không xem build thành công là xác nhận phần cứng hoạt động.
