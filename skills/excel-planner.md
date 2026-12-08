---
name: excel-planner
description: Tạo workbook Excel có cấu trúc cho kế hoạch project, mốc tiến độ, phụ thuộc công việc, rủi ro và quyết định.
---

# Kế hoạch project bằng Excel

Chỉ tạo workbook `.xlsx` khi người dùng yêu cầu kế hoạch Excel hoặc chọn skill này làm đầu ra.

## Quy trình

1. Xác nhận phạm vi project và mức độ chi tiết. Dùng dữ kiện đã có trong repository; để trống người phụ trách/ngày chưa biết, không tự đặt.
2. Tạo workbook có sheet `Overview` và `Plan`. Chỉ thêm `Risks` hoặc `Decisions` khi nguồn thông tin có căn cứ.
3. Mỗi dòng công việc gồm ID ổn định, tên việc, mô tả, ID phụ thuộc, người phụ trách, ngày bắt đầu/kết thúc dự kiến, trạng thái, tiêu chí nghiệm thu và ghi chú. Ghi rõ phụ thuộc; thứ tự dòng không tự có nghĩa là phụ thuộc.
4. Định dạng để dùng được trong Excel: cố định hàng tiêu đề, bật bộ lọc, đặt độ rộng cột dễ đọc, thống nhất định dạng ngày, làm rõ tiêu đề và giới hạn giá trị trạng thái nếu phù hợp.
5. Không tự ý cài package Python hoặc công cụ khác. Dùng thư viện/công cụ XLSX hiện có; nếu thiếu, giải thích trở ngại và hỏi trước khi thêm dependency. Không dùng CSV thay cho file `.xlsx`.
6. Mở hoặc kiểm tra workbook sau khi tạo để xác nhận tên sheet, tiêu đề, công thức (nếu có) và không có dữ liệu bịa đặt.

## Đầu ra

- Dùng đúng nơi lưu người dùng yêu cầu; nếu không có thì đặt trong `plans/` với tên file mô tả rõ
  nội dung.
- Không ghi đè workbook đã có nếu người dùng chưa yêu cầu.
- Trả lại đường dẫn file, tóm tắt các sheet và những trường còn chưa quyết định.
