---
description: "Tasks for producing a verified repository architecture graph image"
---

# Tasks: Code Graph Image

**Input**: Tài liệu thiết kế từ `specs/001-code-graph-image/`

**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `quickstart.md`

**Tests**: Không yêu cầu TDD hoặc test code; có tác vụ xác minh độc lập ảnh PNG theo acceptance scenario.

**Organization**: Các tác vụ được nhóm theo user story để có thể triển khai và kiểm tra đầu ra độc lập.

## Format

- `[P]`: Có thể thực hiện song song vì không phụ thuộc và không sửa cùng đầu ra.
- `[US1]`: Tác vụ thuộc User Story 1 trong `spec.md`.
- Mỗi tác vụ có ID, hành động cụ thể và đường dẫn đầu ra/nguồn cần dùng.

## Phase 1: Setup

**Purpose**: Xác nhận đầu ra và bằng chứng đầu vào trước khi vẽ.

- [X] T001 [P] Xác nhận `output/code-graph.png` chưa tồn tại để không ghi đè ảnh khác; giữ đầu ra trong `output/`.
- [X] T002 [P] Đối chiếu danh sách node/edge trong `specs/001-code-graph-image/research.md` với `README.md`, `firmware/recorder/README.md` và `training_pc/README.md`.

---

## Phase 2: Foundational

**Purpose**: Chuẩn bị môi trường render và chốt ranh giới nội dung dùng chung.

- [X] T003 Kiểm tra Windows `System.Drawing` tạo được bitmap và xác nhận `specs/001-code-graph-image/data-model.md` loại trừ `autogen/`, SDK và quan hệ chưa xác minh.

**Checkpoint**: Renderer và nội dung có bằng chứng; không cài package hay thay đổi source firmware/training.

---

## Phase 3: User Story 1 - Xem quan hệ trong repository (Priority: P1) - MVP

**Goal**: Cung cấp một ảnh kiến trúc/luồng dữ liệu cho toàn project, tách rõ Recorder, inference example và pipeline PC.

**Independent Test**: Mở `output/code-graph.png`; người xem xác định được đường Recorder → PC và không nhầm inference example với model KWS mới đã tích hợp.

### Implementation for User Story 1

- [X] T004 [US1] Tạo `output/code-graph.png` bằng `System.Drawing`, dùng nhóm thiết bị/firmware, VCOM, capture PC, feature/dataset và train/evaluate; thể hiện inference example riêng và trạng thái KWS chưa tích hợp theo `specs/001-code-graph-image/research.md`.
- [X] T005 [US1] Mở lại `output/code-graph.png`, kiểm tra PNG signature/kích thước/khả năng đọc và đối chiếu mọi cạnh với bằng chứng được liệt kê trong `specs/001-code-graph-image/research.md`.

**Checkpoint**: Ảnh PNG đáp ứng độc lập User Story 1 và có thể mở/xem.

---

## Phase 4: Polish & Cross-Cutting Concerns

**Purpose**: Hoàn tất bàn giao mà không thay đổi hành vi project.

- [X] T006 Cập nhật `specs/001-code-graph-image/quickstart.md` với kích thước PNG thực tế và xác nhận repo không có thay đổi source code ngoài ảnh/spec.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: Không có phụ thuộc; T001 và T002 có thể chạy song song.
- **Foundational (Phase 2)**: T003 chạy sau T001/T002 và chặn User Story 1.
- **User Story 1 (Phase 3)**: T004 chạy sau Phase 2; T005 phụ thuộc T004.
- **Polish (Phase 4)**: T006 phụ thuộc T005.

### User Story Dependencies

- **User Story 1 (P1)**: Bắt đầu sau Phase 2; không phụ thuộc user story khác.

### Parallel Opportunities

- Chạy T001 và T002 song song vì chúng kiểm tra đầu ra và bằng chứng ở các file khác nhau.
- Không chạy song song T004 và T005 vì xác minh cần ảnh đã được tạo.

## Implementation Strategy

### MVP First

1. Hoàn tất Phase 1 và Phase 2.
2. Tạo ảnh PNG ở T004.
3. Dừng tại T005 để kiểm tra độc lập ranh giới project, các quan hệ và khả năng đọc.

### Incremental Delivery

Feature chỉ có một user story và một đầu ra tĩnh; không có giai đoạn tích hợp phần cứng hoặc cài dependency.
