# Hiến chương [PROJECT_NAME]
<!-- Ví dụ: Spec Constitution, TaskFlow Constitution, v.v. -->

## Nguyên tắc cốt lõi

### [PRINCIPLE_1_NAME]
<!-- Ví dụ: I. Library-First -->
[PRINCIPLE_1_DESCRIPTION]
<!-- Ví dụ: Mỗi tính năng bắt đầu dưới dạng một thư viện độc lập; thư viện phải tự chứa đầy đủ, có thể kiểm thử độc lập và được tài liệu hóa; phải có mục đích rõ ràng - không tạo thư viện chỉ vì mục đích tổ chức -->

### [PRINCIPLE_2_NAME]
<!-- Ví dụ: II. CLI Interface -->
[PRINCIPLE_2_DESCRIPTION]
<!-- Ví dụ: Mỗi thư viện cung cấp chức năng qua CLI; giao thức văn bản vào/ra: stdin/args → stdout, lỗi → stderr; hỗ trợ JSON và định dạng con người có thể đọc -->

### [PRINCIPLE_3_NAME]
<!-- Ví dụ: III. Test-First (NON-NEGOTIABLE) -->
[PRINCIPLE_3_DESCRIPTION]
<!-- Ví dụ: Bắt buộc áp dụng TDD: viết kiểm thử → người dùng phê duyệt → kiểm thử thất bại → sau đó mới triển khai; bắt buộc tuân thủ nghiêm ngặt chu trình Red-Green-Refactor -->

### [PRINCIPLE_4_NAME]
<!-- Ví dụ: IV. Integration Testing -->
[PRINCIPLE_4_DESCRIPTION]
<!-- Ví dụ: Các lĩnh vực cần kiểm thử tích hợp: kiểm thử hợp đồng cho thư viện mới, thay đổi hợp đồng, giao tiếp giữa các dịch vụ, schema dùng chung -->

### [PRINCIPLE_5_NAME]
<!-- Ví dụ: V. Observability, VI. Versioning & Breaking Changes, VII. Simplicity -->
[PRINCIPLE_5_DESCRIPTION]
<!-- Ví dụ: I/O dạng văn bản giúp dễ gỡ lỗi; bắt buộc ghi nhật ký có cấu trúc; hoặc: định dạng MAJOR.MINOR.BUILD; hoặc: bắt đầu đơn giản, tuân theo nguyên tắc YAGNI -->

## [SECTION_2_NAME]
<!-- Ví dụ: Các ràng buộc bổ sung, yêu cầu bảo mật, tiêu chuẩn hiệu năng, v.v. -->

[SECTION_2_CONTENT]
<!-- Ví dụ: Yêu cầu về bộ công nghệ, tiêu chuẩn tuân thủ, chính sách triển khai, v.v. -->

## [SECTION_3_NAME]
<!-- Ví dụ: Quy trình phát triển, quy trình rà soát, cổng chất lượng, v.v. -->

[SECTION_3_CONTENT]
<!-- Ví dụ: Yêu cầu rà soát mã, các cổng kiểm thử, quy trình phê duyệt triển khai, v.v. -->

## Quản trị
<!-- Ví dụ: Hiến chương có hiệu lực cao hơn mọi thông lệ khác; các sửa đổi cần có tài liệu, phê duyệt và kế hoạch chuyển đổi -->

[GOVERNANCE_RULES]
<!-- Ví dụ: Tất cả PR/đợt rà soát phải xác minh mức độ tuân thủ; độ phức tạp phải được giải trình; sử dụng [GUIDANCE_FILE] làm hướng dẫn phát triển trong thời gian chạy -->

**Phiên bản**: [CONSTITUTION_VERSION] | **Ngày phê duyệt**: [RATIFICATION_DATE] | **Sửa đổi gần nhất**: [LAST_AMENDED_DATE]
<!-- Ví dụ: Phiên bản: 2.1.1 | Ngày phê duyệt: 2025-06-13 | Sửa đổi gần nhất: 2025-07-16 -->
