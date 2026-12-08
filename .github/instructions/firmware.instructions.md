---
applyTo: "firmware/**/*.{c,h,cc,cpp,hpp}"
---

# Quy ước firmware

- Giữ riêng target Recorder và inference demo. Trước khi đổi hành vi runtime, kiểm tra `.slcp` đang
  dùng và giá trị `BUILD_RECORDER_ONLY`.
- Không sửa trực tiếp `firmware/**/autogen/**`. Hãy chỉnh project hoặc cấu hình nguồn rồi regenerate
  theo quy trình Silicon Labs.
- Tái sử dụng board, microphone, DMA, RTOS và peripheral đã chọn. Không thay driver SDK hoặc đổi
  pin/clock của board nếu chưa có yêu cầu và bằng chứng phần cứng.
- Khai báo interface C/C++ rõ ràng, kiểm tra trạng thái trả về từ SDK và theo cách đặt tên/định dạng
  của file lân cận.
- Trước khi sửa C cấp thấp, ISR, buffer hoặc bộ nhớ, đọc checklist trong
  `rules/coding-convention.md`; xác minh thêm theo compiler, MCU và SDK thực tế.
- Firmware hiện dùng MicriumOS. Khi sửa task, ISR, synchronization, timer, delay hoặc stack, áp dụng
  rule trong `rules/coding-convention.md` và tra `firmware/tailieu/micrium.pdf` khi cần; không dùng
  API FreeRTOS thay cho MicriumOS.
- Đọc `AGENTS.md`, `firmware/AGENTS.md` và `rules/coding-convention.md` trước khi sửa. Nếu task khớp
  skill trong `skills/` hoặc môi trường, đọc/nạp skill đó; không dùng skill không liên quan.
- Khi sửa inference, đối chiếu shape và dtype input/output, quantization, frontend, thứ tự nhãn và
  bộ nhớ với metadata triển khai của model.
- Build đúng target cần kiểm tra. Không xem build thành công là xác nhận phần cứng hoạt động.
