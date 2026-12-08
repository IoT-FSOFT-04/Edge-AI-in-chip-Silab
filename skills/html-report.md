---
name: html-report
description: Tạo báo cáo HTML độc lập, rõ ràng và dựa trên bằng chứng từ phân tích project, kết quả kiểm thử, so sánh hoặc trạng thái triển khai.
---

# Báo cáo HTML

Chỉ tạo file HTML độc lập khi người dùng yêu cầu báo cáo HTML hoặc chọn skill này làm đầu ra.

## Quy trình

1. Xác nhận người đọc, câu hỏi cần trả lời, bằng chứng và nơi lưu báo cáo. Nếu thông tin đã rõ thì làm luôn, không hỏi lại.
2. Đọc nguồn liên quan; phân biệt dữ kiện đã xác minh, ước tính và điểm chưa rõ. Không tự đặt ngày,số liệu hoặc kết luận.
3. Tổ chức nội dung phù hợp yêu cầu: tóm tắt, phát hiện, bằng chứng, rủi ro/giới hạn và bước tiếp theo.
4. Tạo một file `.html` tự chứa, có CSS nhúng. Dùng HTML ngữ nghĩa, tương phản dễ đọc, bố cục responsive; dùng bảng hoặc SVG nội tuyến khi hữu ích.
5. Giữ nội dung trong file: không tải script, font, stylesheet, ảnh hoặc dữ liệu từ CDN/dịch vụ ngoài. Escape văn bản không đáng tin cậy trước khi chèn vào HTML.
6. Nếu báo cáo nằm trong repository, liên kết file bằng đường dẫn tương đối. Không đưa secret hoặc mã nguồn không liên quan vào báo cáo.
7. Mở lại file để kiểm tra cấu trúc, liên kết và nội dung chính. Không tuyên bố đã kiểm tra bằng trình duyệt nếu chưa thực hiện bước đó.

## Đầu ra

- Dùng đúng nơi lưu người dùng yêu cầu; nếu không có thì đặt trong `reports/` với tên file mô tả rõ
  nội dung.
- Không ghi đè báo cáo đã có nếu người dùng chưa yêu cầu.
- Trả lại đường dẫn file và tóm tắt ngắn nội dung báo cáo.
