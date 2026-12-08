# Hiến chương project Edge AI in-chip

## Nguyên tắc cốt lõi

### I. Tách biệt các target firmware
Giữ bộ ghi dữ liệu và bản demo suy luận KWS là các mục tiêu build/runtime riêng
biệt, trừ khi có yêu cầu đã được rà soát và nêu rõ việc kết hợp chúng. Hãy xác
minh `.slcp` và tùy chọn CMake được chọn trước khi khẳng định firmware nào đang
chạy.

### II. Giữ nguyên hợp đồng âm thanh và model
Hãy xem định dạng mẫu, cấu hình frontend, hình dạng đặc trưng, chuẩn hóa,
dtype/lượng tử hóa tensor và thứ tự nhãn là một hợp đồng triển khai thống nhất.
Không âm thầm thay đổi một phía hoặc khẳng định tính tương đương giữa PC và MCU
nếu chưa có bằng chứng so sánh.

### III. Không sửa trực tiếp mã SDK được sinh tự động
Hãy thay đổi cấu hình project/component nguồn rồi tạo lại, thay vì chỉnh sửa
trực tiếp `firmware/**/autogen/**`. Tái sử dụng board và driver SDK mà project
đã chọn.

### IV. Xác minh nhận định bằng bằng chứng
Chạy bộ kiểm thử/build phù hợp hẹp nhất cho thay đổi. Phân biệt kiểm thử trên
host, biên dịch firmware, nạp firmware vào thiết bị và hành vi trên phần cứng;
chỉ báo cáo những mức đã thực sự được xác minh.

### V. Bảo toàn nguồn gốc dữ liệu
Bảo toàn nhãn nguồn, nguồn gốc của mẫu và checksum. Không ghi đè các bộ dữ liệu
đã công bố hoặc bịa đặt số liệu, ngày tháng, người phụ trách hay kết quả xác
minh.

## Ràng buộc project

- Firmware đích sử dụng Silicon Labs Simplicity SDK trên EFR32MG26 / BRD2608A.
- Bộ trích xuất đặc trưng trên host dùng cho môi trường production sử dụng
  audio frontend của Silicon Labs; việc thay thế cần có thay đổi hợp đồng được
  chủ động thực hiện và được xác minh.
- Ưu tiên các component SDK và dependency hiện có trong repository thay vì
  driver hoặc dependency mới.

## Quy trình phát triển

- Đọc root `AGENTS.md`, `README.md`, AGENT gần nhất trong module bị ảnh hưởng,
  rule `rules/coding-convention.md` và các hướng dẫn `.github/instructions/`
  áp dụng trước khi thực hiện thay đổi liên quan đến nhiều thư mục hoặc riêng
  cho một target.
- Đảm bảo các thay đổi tích hợp model phù hợp với `deployment.json` và
  `training_input_contract.json`; xử lý rõ ràng mọi metadata mâu thuẫn.
- Cập nhật tài liệu và kiểm thử bị ảnh hưởng trực tiếp khi có thay đổi hành vi.
- Không bao giờ xem build thành công là bằng chứng xác minh trên phần cứng.

## Quản trị

Bản hiến chương này là bản nháp được xây dựng dựa trên hướng dẫn và kiến trúc
repository hiện tại. Không được xem đây là tài liệu đã được nhóm phê chuẩn. Chỉ
sửa đổi sau khi rà soát thay đổi với các bên liên quan của project; cập nhật
các hướng dẫn liên quan khi một nguyên tắc đã thống nhất thay đổi.

**Phiên bản**: 0.1.0 | **Trạng thái**: Bản nháp, chờ phê duyệt
