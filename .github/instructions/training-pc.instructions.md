---
applyTo: "training_pc/**/*.{c,cc,cpp,h,hpp,py}"
---

# Quy ước công cụ PC và dataset

- Trước khi sửa, đọc root `AGENTS.md`, `training_pc/AGENTS.md` và `rules/coding-convention.md`. Nếu
  task khớp skill trong `skills/` hoặc môi trường, đọc/nạp skill đó; chỉ dùng skill liên quan.
- Tách riêng các bước kiểm tra WAV, trích feature, đóng gói dataset, huấn luyện và đánh giá. Không
  tự ý đổi nhãn hoặc tiền xử lý.
- Bộ trích feature production dùng frontend của Silicon Labs SDK. Không thay bằng DSP Python nếu
  chưa chủ động đổi hợp đồng feature và kiểm chứng kết quả.
- Giữ nguyên hợp đồng input, thứ tự nhãn, nguồn gốc dataset và checksum. Không ghi đè dataset đã xử
  lý; xuất vào thư mục mới.
- Giữ đường dẫn portable và tương thích Windows theo workflow hiện có. Báo rõ khi thiếu dependency
  hoặc input không hợp lệ.
- Với hành vi mới hoặc được sửa, thêm kiểm thử tập trung và chạy lệnh kiểm tra hẹp nhất phù hợp.
