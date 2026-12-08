# Feature Specification: Code Graph Image

**Feature Branch**: `not-created`

**Created**: 2026-12-08

**Status**: Draft

**Input**: Tạo một ảnh code graph dạng sơ đồ kiến trúc/luồng dữ liệu cho toàn repository, bao gồm firmware và `training_pc`.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Xem quan hệ trong repository (Priority: P1)

Người đóng góp muốn xem một hình ảnh thể hiện kiến trúc và luồng dữ liệu chính của repository, bao gồm firmware Recorder, các công cụ PC và project inference example được tách riêng.

**Why this priority**: Repository có firmware Recorder, project inference example và pipeline xử lý/training trên PC. Hình ảnh cần giúp phân biệt các phần đang hoạt động với phần chưa tích hợp.

**Independent Test**: Một người đóng góp mở ảnh PNG và xác định được đường đi dữ liệu từ Recorder qua PC cùng ranh giới giữa các project mà không cần suy đoán từ tên file.

**Acceptance Scenarios**:

1. **Given** repository hiện tại, **When** người đóng góp mở hình, **Then** các thành phần trong phạm vi đã chọn và quan hệ giữa chúng được thể hiện rõ.
2. **Given** Recorder và inference example là hai project riêng, **When** hình thể hiện firmware, **Then** chúng không bị hiểu nhầm là một firmware đã tích hợp model KWS mới.

### Edge Cases

- Mã sinh tự động hoặc SDK bên thứ ba không thuộc sơ đồ kiến trúc cấp cao và không được làm graph quá lớn.
- Một quan hệ không thể xác minh từ repository không được thể hiện như sự thật đã triển khai.
- Tên hoặc đường dẫn có thể dài, trùng lặp hoặc không đọc được khi thu nhỏ hình.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Hình ảnh PHẢI thể hiện kiến trúc cấp cao và luồng dữ liệu chính giữa firmware, công cụ PC, dữ liệu và model.
- **FR-002**: Phạm vi PHẢI bao gồm các thành phần chính trong `firmware/` và `training_pc/`; không đưa mã SDK/autogen vào graph.
- **FR-003**: Kết quả PHẢI là một ảnh PNG tĩnh; không yêu cầu thêm công cụ tái tạo graph.
- **FR-004**: Mọi thành phần và quan hệ được thể hiện PHẢI dựa trên bằng chứng trong repository; nội dung dự kiến hoặc chưa tích hợp phải được phân biệt với trạng thái hiện tại.
- **FR-005**: Hình ảnh PHẢI có nhãn và chú giải đủ rõ để người đọc nhận biết thành phần cùng ý nghĩa của các quan hệ.

### Key Entities *(include if feature involves data)*

- **Thành phần**: Một project, module, file hoặc symbol thuộc phạm vi graph đã chọn.
- **Quan hệ**: Mối liên hệ có bằng chứng giữa hai thành phần, được ghi nhãn theo ý nghĩa đã chọn.
- **Hình ảnh graph**: Đầu ra người dùng mở để xem các thành phần và quan hệ.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Người đọc xác định được các thành phần chính cùng luồng Recorder → PC trong vòng 2 phút khi xem thử.
- **SC-002**: 100% quan hệ trên hình có căn cứ trong repository; không có quan hệ chưa xác minh được trình bày như đã triển khai.
- **SC-003**: Người đọc phân biệt được Recorder, inference example và phần KWS chưa tích hợp nếu các phần đó nằm trong phạm vi được chọn.
- **SC-004**: Hình được tạo thành công và mở được bằng công cụ xem ảnh thông dụng.

## Assumptions

- Repository hiện tại là nguồn sự thật; không suy luận trạng thái từ cấu hình hoặc dữ liệu sinh cục bộ không được quản lý.
- Yêu cầu chỉ tạo hình graph, không thay đổi hành vi firmware hay pipeline training.
- Chỉ cần ảnh PNG một lần; không cần thêm script hoặc dependency để tái tạo.
- Sơ đồ ở mức kiến trúc/luồng dữ liệu, không phải call graph hay đồ thị include/import của từng source file.
- Model KWS mới chưa được xác nhận tích hợp hoặc chạy trên MCU; hình không được mô tả nó như tính năng firmware hiện hành.
