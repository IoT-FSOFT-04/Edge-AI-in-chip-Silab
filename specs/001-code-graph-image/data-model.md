# Data Model: Code Graph Image

Đây là mô hình khái niệm cho ảnh tĩnh, không phải schema lưu trữ hay API runtime.

## Node

- `id`: định danh duy nhất trong ảnh.
- `label`: tên thành phần hiển thị.
- `category`: thiết bị, firmware, giao tiếp, công cụ PC, dữ liệu hoặc model.
- `status`: hiện hành, example riêng hoặc chưa tích hợp.
- `evidence`: đường dẫn tài liệu/source xác nhận node.

## Edge

- `from`: node nguồn.
- `to`: node đích.
- `label`: quan hệ hoặc dữ liệu đi qua.
- `status`: quan hệ đang dùng hoặc bước tương lai/chưa tích hợp.
- `evidence`: đường dẫn xác nhận quan hệ.

## Graph Image

- `path`: `output/code-graph.png`.
- `format`: PNG.
- `scope`: các thành phần chính của `firmware/` và `training_pc/`.
- `legend`: giải thích nhóm node, kiểu đường nối và trạng thái triển khai.

## Validation Rules

- Mỗi node và edge phải có bằng chứng trong repository.
- Edge chưa triển khai không được vẽ giống edge đang hoạt động.
- Recorder và inference example luôn là hai node/nhánh riêng.
- Mã `autogen` và SDK bên thứ ba không phải node trong sơ đồ cấp cao.
