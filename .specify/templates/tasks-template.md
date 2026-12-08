---

description: "Task list template for feature implementation"
---

# Tasks: [FEATURE NAME]

**Input**: Tài liệu thiết kế từ `/specs/[###-feature-name]/`

**Prerequisites**: plan.md (bắt buộc), spec.md (bắt buộc đối với câu chuyện người dùng), research.md, data-model.md, contracts/

**Tests**: Các ví dụ bên dưới có bao gồm các tác vụ kiểm thử. Kiểm thử là TÙY CHỌN - chỉ đưa vào nếu đặc tả tính năng yêu cầu rõ ràng.

**Organization**: Các tác vụ được nhóm theo câu chuyện người dùng để có thể triển khai và kiểm thử độc lập từng câu chuyện.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Có thể thực hiện song song (các tệp khác nhau, không có phụ thuộc)
- **[Story]**: Tác vụ này thuộc câu chuyện người dùng nào (ví dụ: US1, US2, US3)
- Ghi rõ đường dẫn tệp chính xác trong phần mô tả

## Path Conventions

- **Single project**: `src/`, `tests/` ở thư mục gốc repository
- **Web app**: `backend/src/`, `frontend/src/`
- **Mobile**: `api/src/`, `ios/src/` hoặc `android/src/`
- Các đường dẫn bên dưới giả định đây là project đơn - điều chỉnh theo cấu trúc trong plan.md

<!--
  ============================================================================
  IMPORTANT: Các tác vụ bên dưới chỉ là TÁC VỤ MẪU nhằm mục đích minh họa.

  Lệnh /speckit-tasks PHẢI thay thế chúng bằng các tác vụ thực tế dựa trên:
  - Câu chuyện người dùng trong spec.md (cùng mức ưu tiên P1, P2, P3...)
  - Yêu cầu tính năng trong plan.md
  - Thực thể trong data-model.md
  - Endpoint trong contracts/

  Tác vụ PHẢI được sắp xếp theo từng câu chuyện người dùng để mỗi câu chuyện có thể:
  - Được triển khai độc lập
  - Được kiểm thử độc lập
  - Được bàn giao như một phần tăng trưởng của MVP

  KHÔNG giữ lại các tác vụ mẫu này trong tệp tasks.md được tạo.
  ============================================================================
-->

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Khởi tạo project và cấu trúc cơ bản

- [ ] T001 Tạo cấu trúc project theo kế hoạch triển khai
- [ ] T002 Khởi tạo project [language] với các dependency của [framework]
- [ ] T003 [P] Cấu hình công cụ lint và định dạng mã

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Hạ tầng cốt lõi PHẢI hoàn tất trước khi có thể triển khai BẤT KỲ câu chuyện người dùng nào

**⚠️ CRITICAL**: Không thể bắt đầu công việc cho bất kỳ câu chuyện người dùng nào cho đến khi hoàn tất phase này

Ví dụ về các tác vụ nền tảng (điều chỉnh theo project của bạn):

- [ ] T004 Thiết lập schema cơ sở dữ liệu và framework migration
- [ ] T005 [P] Triển khai framework xác thực/ủy quyền
- [ ] T006 [P] Thiết lập định tuyến API và cấu trúc middleware
- [ ] T007 Tạo các model/entity cơ sở mà mọi câu chuyện đều phụ thuộc
- [ ] T008 Cấu hình hạ tầng xử lý lỗi và ghi nhật ký
- [ ] T009 Thiết lập quản lý cấu hình môi trường

**Checkpoint**: Nền tảng đã sẵn sàng - giờ đây có thể bắt đầu triển khai song song các câu chuyện người dùng

---

## Phase 3: User Story 1 - [Title] (Priority: P1) 🎯 MVP

**Goal**: [Brief description of what this story delivers]

**Independent Test**: [How to verify this story works on its own]

### Tests for User Story 1 (OPTIONAL - only if tests requested) ⚠️

> **NOTE: Viết các bài kiểm thử này TRƯỚC TIÊN, đảm bảo chúng THẤT BẠI trước khi triển khai**

- [ ] T010 [P] [US1] Kiểm thử hợp đồng cho [endpoint] trong tests/contract/test_[name].py
- [ ] T011 [P] [US1] Kiểm thử tích hợp cho [user journey] trong tests/integration/test_[name].py

### Implementation for User Story 1

- [ ] T012 [P] [US1] Tạo model [Entity1] trong src/models/[entity1].py
- [ ] T013 [P] [US1] Tạo model [Entity2] trong src/models/[entity2].py
- [ ] T014 [US1] Triển khai [Service] trong src/services/[service].py (phụ thuộc vào T012, T013)
- [ ] T015 [US1] Triển khai [endpoint/feature] trong src/[location]/[file].py
- [ ] T016 [US1] Bổ sung xác thực dữ liệu và xử lý lỗi
- [ ] T017 [US1] Bổ sung ghi nhật ký cho các thao tác của câu chuyện người dùng 1

**Checkpoint**: Đến thời điểm này, User Story 1 cần hoạt động đầy đủ và có thể kiểm thử độc lập

---

## Phase 4: User Story 2 - [Title] (Priority: P2)

**Goal**: [Brief description of what this story delivers]

**Independent Test**: [How to verify this story works on its own]

### Tests for User Story 2 (OPTIONAL - only if tests requested) ⚠️

- [ ] T018 [P] [US2] Kiểm thử hợp đồng cho [endpoint] trong tests/contract/test_[name].py
- [ ] T019 [P] [US2] Kiểm thử tích hợp cho [user journey] trong tests/integration/test_[name].py

### Implementation for User Story 2

- [ ] T020 [P] [US2] Tạo model [Entity] trong src/models/[entity].py
- [ ] T021 [US2] Triển khai [Service] trong src/services/[service].py
- [ ] T022 [US2] Triển khai [endpoint/feature] trong src/[location]/[file].py
- [ ] T023 [US2] Tích hợp với các thành phần của User Story 1 (nếu cần)

**Checkpoint**: Đến thời điểm này, cả User Story 1 VÀ User Story 2 cần hoạt động độc lập

---

## Phase 5: User Story 3 - [Title] (Priority: P3)

**Goal**: [Brief description of what this story delivers]

**Independent Test**: [How to verify this story works on its own]

### Tests for User Story 3 (OPTIONAL - only if tests requested) ⚠️

- [ ] T024 [P] [US3] Kiểm thử hợp đồng cho [endpoint] trong tests/contract/test_[name].py
- [ ] T025 [P] [US3] Kiểm thử tích hợp cho [user journey] trong tests/integration/test_[name].py

### Implementation for User Story 3

- [ ] T026 [P] [US3] Tạo model [Entity] trong src/models/[entity].py
- [ ] T027 [US3] Triển khai [Service] trong src/services/[service].py
- [ ] T028 [US3] Triển khai [endpoint/feature] trong src/[location]/[file].py

**Checkpoint**: Giờ đây, tất cả câu chuyện người dùng cần hoạt động độc lập

---

[Add more user story phases as needed, following the same pattern]

---

## Phase N: Polish & Cross-Cutting Concerns

**Purpose**: Các cải tiến ảnh hưởng đến nhiều câu chuyện người dùng

- [ ] TXXX [P] Cập nhật tài liệu trong firmware/tailieu/
- [ ] TXXX Dọn dẹp mã và tái cấu trúc
- [ ] TXXX Tối ưu hiệu năng trên tất cả câu chuyện
- [ ] TXXX [P] Bổ sung kiểm thử unit (nếu được yêu cầu) trong tests/unit/
- [ ] TXXX Tăng cường bảo mật
- [ ] TXXX Chạy xác minh quickstart.md

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: Không có phụ thuộc - có thể bắt đầu ngay
- **Foundational (Phase 2)**: Phụ thuộc vào việc hoàn tất Setup - CHẶN tất cả câu chuyện người dùng
- **User Stories (Phase 3+)**: Tất cả đều phụ thuộc vào việc hoàn tất phase Foundational
  - Sau đó có thể thực hiện song song các câu chuyện người dùng (nếu có đủ nhân lực)
  - Hoặc thực hiện tuần tự theo thứ tự ưu tiên (P1 → P2 → P3)
- **Polish (Final Phase)**: Phụ thuộc vào việc hoàn tất tất cả câu chuyện người dùng mong muốn

### User Story Dependencies

- **User Story 1 (P1)**: Có thể bắt đầu sau Foundational (Phase 2) - Không phụ thuộc vào câu chuyện nào khác
- **User Story 2 (P2)**: Có thể bắt đầu sau Foundational (Phase 2) - Có thể tích hợp với US1 nhưng vẫn cần kiểm thử độc lập được
- **User Story 3 (P3)**: Có thể bắt đầu sau Foundational (Phase 2) - Có thể tích hợp với US1/US2 nhưng vẫn cần kiểm thử độc lập được

### Within Each User Story

- Kiểm thử (nếu có) PHẢI được viết và PHẢI THẤT BẠI trước khi triển khai
- Model trước service
- Service trước endpoint
- Triển khai cốt lõi trước khi tích hợp
- Hoàn tất câu chuyện trước khi chuyển sang mức ưu tiên tiếp theo

### Parallel Opportunities

- Tất cả tác vụ Setup được đánh dấu [P] có thể thực hiện song song
- Tất cả tác vụ Foundational được đánh dấu [P] có thể thực hiện song song (trong Phase 2)
- Khi phase Foundational hoàn tất, có thể bắt đầu song song tất cả câu chuyện người dùng (nếu nhóm đủ khả năng)
- Tất cả kiểm thử của một câu chuyện người dùng được đánh dấu [P] có thể thực hiện song song
- Các model trong một câu chuyện được đánh dấu [P] có thể tạo song song
- Các thành viên khác nhau trong nhóm có thể cùng thực hiện song song những câu chuyện người dùng khác nhau

---

## Parallel Example: User Story 1

```bash
# Launch all tests for User Story 1 together (if tests requested):
Task: "Contract test for [endpoint] in tests/contract/test_[name].py"
Task: "Integration test for [user journey] in tests/integration/test_[name].py"

# Launch all models for User Story 1 together:
Task: "Create [Entity1] model in src/models/[entity1].py"
Task: "Create [Entity2] model in src/models/[entity2].py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Hoàn tất Phase 1: Setup
2. Hoàn tất Phase 2: Foundational (QUAN TRỌNG - chặn mọi câu chuyện)
3. Hoàn tất Phase 3: User Story 1
4. **DỪNG LẠI và XÁC MINH**: Kiểm thử độc lập User Story 1
5. Triển khai/trình diễn nếu đã sẵn sàng

### Incremental Delivery

1. Hoàn tất Setup + Foundational → Nền tảng đã sẵn sàng
2. Thêm User Story 1 → Kiểm thử độc lập → Triển khai/Trình diễn (MVP!)
3. Thêm User Story 2 → Kiểm thử độc lập → Triển khai/Trình diễn
4. Thêm User Story 3 → Kiểm thử độc lập → Triển khai/Trình diễn
5. Mỗi câu chuyện bổ sung giá trị mà không làm hỏng các câu chuyện trước đó

### Parallel Team Strategy

Khi có nhiều lập trình viên:

1. Nhóm cùng hoàn tất Setup + Foundational
2. Sau khi hoàn tất Foundational:
   - Lập trình viên A: User Story 1
   - Lập trình viên B: User Story 2
   - Lập trình viên C: User Story 3
3. Hoàn tất và tích hợp độc lập các câu chuyện

---

## Notes

- Tác vụ [P] = các tệp khác nhau, không có phụ thuộc
- Nhãn [Story] liên kết tác vụ với một câu chuyện người dùng cụ thể để có thể truy vết
- Mỗi câu chuyện người dùng cần có thể hoàn tất và kiểm thử độc lập
- Xác minh kiểm thử thất bại trước khi triển khai
- Commit sau mỗi tác vụ hoặc nhóm tác vụ hợp lý
- Dừng tại bất kỳ checkpoint nào để xác minh độc lập câu chuyện
- Tránh: tác vụ mơ hồ, xung đột khi sửa cùng tệp, phụ thuộc chéo giữa các câu chuyện làm mất tính độc lập
