# Danh sách kiểm tra [CHECKLIST TYPE]: [FEATURE NAME]

**Purpose**: [Brief description of what this checklist covers]
**Created**: [DATE]
**Feature**: [Link to spec.md or relevant documentation]

**Note**: Danh sách kiểm tra tùy chỉnh này được lệnh `/speckit-checklist` tạo dựa trên bối cảnh và yêu cầu của tính năng.
**Review Ownership**: Danh sách kiểm tra này là tài liệu rà soát chất lượng yêu cầu do người đánh giá phụ trách. Chỉ đánh dấu mục `[x]` khi người đánh giá xác định tiêu chí chất lượng yêu cầu đã được đáp ứng.
**Marker Semantics**: `[x]` nghĩa là tiêu chí đã được rà soát và đáp ứng về chất lượng yêu cầu. Điều đó không có nghĩa là công việc triển khai đã hoàn tất.

<!--
  ============================================================================
  IMPORTANT: Các mục kiểm tra bên dưới chỉ là MỤC MẪU để minh họa.

  Lệnh /speckit-checklist PHẢI thay thế chúng bằng các mục thực tế dựa trên:
  - Yêu cầu cụ thể của người dùng về checklist
  - Yêu cầu của tính năng trong spec.md
  - Bối cảnh kỹ thuật trong plan.md
  - Chi tiết triển khai trong tasks.md

  KHÔNG giữ lại các mục mẫu này trong tệp checklist được tạo.
  ============================================================================
-->

## [Nhóm 1]

- [ ] CHK001 Mục kiểm tra đầu tiên với hành động rõ ràng
- [ ] CHK002 Mục kiểm tra thứ hai
- [ ] CHK003 Mục kiểm tra thứ ba

## [Nhóm 2]

- [ ] CHK004 Một mục khác trong danh mục này
- [ ] CHK005 Mục có tiêu chí cụ thể
- [ ] CHK006 Mục cuối cùng trong danh mục này

## Ghi chú

- Chỉ đánh dấu mục `[x]` sau khi việc rà soát xác nhận tiêu chí chất lượng yêu cầu đã được đáp ứng
- Để trống các mục vẫn cần được làm rõ, chỉnh sửa hoặc người đánh giá xem xét
- `/speckit-implement` đọc trạng thái ô đánh dấu trong checklist như một điều kiện và không được sửa các dấu này
- `checklists/requirements.md` có vòng đời riêng được duy trì bởi `/speckit-specify` và `/speckit-clarify`
- Thêm nhận xét hoặc phát hiện trực tiếp tại dòng liên quan
- Liên kết đến các tài nguyên hoặc tài liệu phù hợp
- Đánh số các mục tuần tự để dễ tham chiếu
