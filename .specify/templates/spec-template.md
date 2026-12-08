# Feature Specification: [FEATURE NAME]

**Feature Branch**: `[###-feature-name]`

**Created**: [DATE]

**Status**: Draft

**Input**: Mô tả của người dùng: "$ARGUMENTS"

## User Scenarios & Testing *(mandatory)*

<!--
  IMPORTANT: Các câu chuyện người dùng cần được XẾP ƯU TIÊN thành những hành trình người dùng theo thứ tự quan trọng.
  Mỗi câu chuyện/hành trình người dùng phải CÓ THỂ KIỂM THỬ ĐỘC LẬP - nghĩa là nếu chỉ triển khai MỘT câu chuyện,
  bạn vẫn có được một MVP (sản phẩm khả dụng tối thiểu) mang lại giá trị.

  Gán mức ưu tiên (P1, P2, P3, v.v.) cho mỗi câu chuyện, trong đó P1 là mức quan trọng nhất.
  Hãy xem mỗi câu chuyện như một lát cắt chức năng độc lập có thể:
  - Được phát triển độc lập
  - Được kiểm thử độc lập
  - Được triển khai độc lập
  - Được trình diễn riêng cho người dùng
-->

### User Story 1 - [Brief Title] (Priority: P1)

[Describe this user journey in plain language]

**Why this priority**: [Explain the value and why it has this priority level]

**Independent Test**: [Describe how this can be tested independently - e.g., "Can be fully tested by [specific action] and delivers [specific value]"]

**Acceptance Scenarios**:

1. **Given** [initial state], **When** [action], **Then** [expected outcome]
2. **Given** [initial state], **When** [action], **Then** [expected outcome]

---

### User Story 2 - [Brief Title] (Priority: P2)

[Describe this user journey in plain language]

**Why this priority**: [Explain the value and why it has this priority level]

**Independent Test**: [Describe how this can be tested independently]

**Acceptance Scenarios**:

1. **Given** [initial state], **When** [action], **Then** [expected outcome]

---

### User Story 3 - [Brief Title] (Priority: P3)

[Describe this user journey in plain language]

**Why this priority**: [Explain the value and why it has this priority level]

**Independent Test**: [Describe how this can be tested independently]

**Acceptance Scenarios**:

1. **Given** [initial state], **When** [action], **Then** [expected outcome]

---

[Add more user stories as needed, each with an assigned priority]

### Edge Cases

<!--
  ACTION REQUIRED: Nội dung trong phần này là các giá trị giữ chỗ.
  Hãy điền các trường hợp biên phù hợp.
-->

- Điều gì xảy ra khi gặp [boundary condition]?
- Hệ thống xử lý [error scenario] như thế nào?

## Requirements *(mandatory)*

<!--
  ACTION REQUIRED: Nội dung trong phần này là các giá trị giữ chỗ.
  Hãy điền các yêu cầu chức năng phù hợp.
-->

### Functional Requirements

- **FR-001**: Hệ thống PHẢI [specific capability, e.g., "allow users to create accounts"]
- **FR-002**: Hệ thống PHẢI [specific capability, e.g., "validate email addresses"]
- **FR-003**: Người dùng PHẢI có thể [key interaction, e.g., "reset their password"]
- **FR-004**: Hệ thống PHẢI [data requirement, e.g., "persist user preferences"]
- **FR-005**: Hệ thống PHẢI [behavior, e.g., "log all security events"]

*Ví dụ về cách đánh dấu các yêu cầu chưa rõ:*

- **FR-006**: Hệ thống PHẢI xác thực người dùng bằng [NEEDS CLARIFICATION: auth method not specified - email/password, SSO, OAuth?]
- **FR-007**: Hệ thống PHẢI lưu giữ dữ liệu người dùng trong [NEEDS CLARIFICATION: retention period not specified]

### Key Entities *(include if feature involves data)*

- **[Entity 1]**: [What it represents, key attributes without implementation]
- **[Entity 2]**: [What it represents, relationships to other entities]

## Success Criteria *(mandatory)*

<!--
  ACTION REQUIRED: Xác định các tiêu chí thành công có thể đo lường.
  Các tiêu chí này phải độc lập với công nghệ và có thể đo lường được.
-->

### Measurable Outcomes

- **SC-001**: [Measurable metric, e.g., "Users can complete account creation in under 2 minutes"]
- **SC-002**: [Measurable metric, e.g., "System handles 1000 concurrent users without degradation"]
- **SC-003**: [User satisfaction metric, e.g., "90% of users successfully complete primary task on first attempt"]
- **SC-004**: [Business metric, e.g., "Reduce support tickets related to [X] by 50%"]

## Assumptions

<!--
  ACTION REQUIRED: Nội dung trong phần này là các giá trị giữ chỗ.
  Hãy điền các giả định phù hợp dựa trên những giá trị mặc định hợp lý
  được chọn khi mô tả tính năng chưa nêu rõ một số chi tiết.
-->

- [Assumption about target users, e.g., "Users have stable internet connectivity"]
- [Assumption about scope boundaries, e.g., "Mobile support is out of scope for v1"]
- [Assumption about data/environment, e.g., "Existing authentication system will be reused"]
- [Dependency on existing system/service, e.g., "Requires access to the existing user profile API"]
