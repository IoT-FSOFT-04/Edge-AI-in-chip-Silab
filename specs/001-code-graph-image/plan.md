# Implementation Plan: Code Graph Image

**Branch**: `main` (feature slug: `001-code-graph-image`; no feature branch created) | **Date**: 2026-12-08 | **Spec**: [spec.md](spec.md)

**Input**: Đặc tả tính năng từ `specs/001-code-graph-image/spec.md`

## Summary

Tạo một ảnh PNG tĩnh mô tả kiến trúc và luồng dữ liệu chính của repository dựa trên tài liệu và cấu hình hiện có. Sơ đồ phải tách Recorder, inference example và pipeline PC thành các nhánh đúng trạng thái; không mô tả model KWS mới như đã tích hợp trên MCU. Dùng `System.Drawing` sẵn có trên Windows để vẽ, không cài thêm graph package hoặc thêm generator vào repository.

## Technical Context

**Language/Version**: PowerShell 5.1 và .NET `System.Drawing` dùng một lần trên Windows.

**Primary Dependencies**: `System.Drawing` có sẵn; không dùng Graphviz/Pillow vì không được cài và không cần thêm dependency.

**Storage**: `output/code-graph.png`.

**Testing**: Kiểm tra PNG signature, kích thước ảnh và mở lại bằng GDI+; rà soát nhãn/cạnh với nguồn tài liệu repository.

**Target Platform**: Windows workstation; đầu ra là PNG portable.

**Project Type**: Tạo tài liệu hình ảnh tĩnh; không sửa firmware, pipeline hoặc thêm công cụ runtime.

**Performance Goals**: Sơ đồ đọc được ở kích thước thực và người đọc xác định được luồng Recorder → PC trong vòng 2 phút.

**Constraints**: Chỉ đưa vào quan hệ có bằng chứng; loại mã `autogen`/SDK; phân biệt inference example và model KWS mới chưa tích hợp.

**Scale/Scope**: Toàn repository ở mức thành phần chính; giữ khoảng 8–10 node để tránh biến ảnh kiến trúc thành call graph quá tải.

## Constitution Check

- **I. Tách biệt các target firmware — PASS**: Recorder và project inference example được biểu diễn riêng.
- **II. Giữ hợp đồng âm thanh/model — PASS**: Chỉ chú giải thông tin đã có trong README; không thay đổi preprocessing, tensor hoặc model.
- **III. Không sửa mã SDK sinh tự động — PASS**: Không sửa source firmware hay `autogen/`.
- **IV. Xác minh bằng bằng chứng — PASS**: Mọi cạnh và trạng thái lấy từ tài liệu/module README đã đọc; ảnh được kiểm tra sau khi tạo.
- **V. Bảo toàn nguồn gốc dữ liệu — PASS**: Không sửa dataset hoặc metadata; chỉ nêu số liệu được README hiện hành xác nhận.

**Kết quả cổng**: Đạt trước và sau thiết kế; không có vi phạm cần ngoại lệ.

## Project Structure

### Documentation (this feature)

```text
specs/001-code-graph-image/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── checklists/requirements.md
└── tasks.md
```

### Deliverable

```text
output/
└── code-graph.png
```

### Source Code

Không có thay đổi source code. Ảnh được tạo một lần bằng công cụ đồ họa có sẵn trên Windows.

**Structure Decision**: Lưu một PNG duy nhất trong `output/`; không thêm script/package vì đầu ra được xác nhận là ảnh tĩnh dùng một lần.
