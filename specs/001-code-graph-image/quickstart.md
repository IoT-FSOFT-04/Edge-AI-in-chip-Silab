# Quickstart: Code Graph Image

## Điều kiện

- Dùng Windows workstation với .NET `System.Drawing`.
- Tài liệu nguồn phải khớp với trạng thái repository được vẽ.

## Xác thực đầu ra

1. Xác nhận `output/code-graph.png` tồn tại.
2. Mở PNG bằng Windows Photos hoặc trình xem ảnh thông dụng.
3. Kiểm tra ảnh thể hiện Recorder → VCOM → GUI/WAV → feature extraction/dataset → PC train/evaluate.
4. Kiểm tra inference example `on/off` + LED đứng riêng; model KWS mới được đánh dấu chưa tích hợp vào MCU.
5. Đối chiếu các node/cạnh với `README.md`, `firmware/recorder/README.md` và `training_pc/README.md`.

## Kết quả mong đợi

- PNG mở được, nhãn và chú giải đọc được ở kích thước hiển thị.
- Không có cạnh nào khẳng định model KWS mới đang chạy trên MCU.
- Không có source code, dataset hoặc cấu hình firmware nào bị thay đổi bởi đầu ra này.

## Đầu ra đã xác minh

- `output/code-graph.png`: 3300 × 1760 pixels.
- PNG signature hợp lệ; Windows GDI+ mở lại ảnh thành công và báo đúng kích thước.

Đây là đầu ra tĩnh một lần; không có lệnh CLI hay generator được thêm vào project.
