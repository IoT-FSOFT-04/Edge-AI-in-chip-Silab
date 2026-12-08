---
name: "speckit-plan"
description: "Thực hiện quy trình lập kế hoạch triển khai bằng mẫu plan để tạo các tài liệu thiết kế."
compatibility: "Yêu cầu cấu trúc dự án spec-kit có thư mục .specify/"
metadata:
  author: "github-spec-kit"
  source: "templates/commands/plan.md"
  version: "1.4.8"
---


## Đầu vào của người dùng

```text
$ARGUMENTS
```

Bạn **PHẢI** xem xét đầu vào của người dùng trước khi tiếp tục (nếu đầu vào không rỗng).

## Kiểm tra trước khi thực thi

**Kiểm tra các extension hook (trước khi lập kế hoạch)**:
- Kiểm tra xem `.specify/extensions.yml` có tồn tại ở thư mục gốc của dự án hay không.
- Nếu có, hãy đọc tệp và tìm các mục trong khóa `hooks.before_plan`
- Nếu không thể phân tích cú pháp YAML hoặc YAML không hợp lệ, không được âm thầm bỏ qua: hãy cho người dùng biết không thể đọc `.specify/extensions.yml` (kèm lỗi parser) và chưa kiểm tra hook nào, bao gồm cả các hook bắt buộc (`optional: false`) được đăng ký tại đó, sau đó tiếp tục như bình thường
- Loại bỏ các hook có `enabled` được đặt tường minh thành `false`. Mặc định xem các hook không có trường `enabled` là được bật.
- Với từng hook còn lại, **không** cố diễn giải hoặc đánh giá biểu thức `condition` của hook:
  - Nếu hook không có trường `condition`, hoặc trường này là null/rỗng, hãy xem hook là có thể thực thi
  - Nếu hook có `condition` không rỗng, hãy bỏ qua hook và để phần triển khai HookExecutor đánh giá điều kiện
- Khi tạo lệnh gọi từ tên lệnh của hook, hãy thay dấu chấm (`.`) bằng dấu gạch nối (`-`). Ví dụ: `speckit.git.commit` → `/speckit-git-commit`.
- Với mỗi hook có thể thực thi, xuất nội dung sau dựa trên cờ `optional`:
  - **Hook tùy chọn** (`optional: true`):
    ```
    ## Hook mở rộng

    **Hook trước tùy chọn**: {extension}
    Lệnh: `/{command}`
    Mô tả: {description}

    Lời nhắc: {prompt}
    Để thực thi: `/{command}`
    ```
  - **Hook bắt buộc** (`optional: false`):
    ```
    ## Hook mở rộng

    **Hook trước tự động**: {extension}
    Đang thực thi: `/{command}`
    EXECUTE_COMMAND: {command}

    Chờ kết quả của lệnh hook trước khi chuyển sang phần Đề cương.
    ```
    Sau khi xuất khối trên, bạn **PHẢI** thực sự gọi hook và chờ hook hoàn tất trước khi tiếp tục. Chạy hook theo cách bạn sẽ tự chạy lệnh trong agent/phiên này (cách gọi có thể khác với mã `{command}` được hiển thị ở trên, ví dụ agent ở chế độ skills chạy lệnh dưới dạng `/skill:speckit-...` hoặc `$speckit-...`). Chỉ xuất khối đó không có nghĩa là hook đã được chạy.
- Nếu không có hook nào được đăng ký hoặc `.specify/extensions.yml` không tồn tại, hãy âm thầm bỏ qua

## Đề cương

1. **Thiết lập**: Chạy `.specify/scripts/powershell/setup-plan.ps1 -Json` từ thư mục gốc của repo và phân tích JSON để lấy FEATURE_SPEC, IMPL_PLAN, FEATURE_DIR, BRANCH. Với dấu nháy đơn trong đối số như "I'm Groot", hãy dùng cú pháp escape: ví dụ 'I'\''m Groot' (hoặc dùng dấu nháy kép nếu có thể: "I'm Groot").

2. **Nạp ngữ cảnh**: Đọc FEATURE_SPEC và `.specify/memory/constitution.md`. Nạp mẫu IMPL_PLAN (đã được sao chép).

3. **Thực hiện quy trình lập kế hoạch**: Làm theo cấu trúc trong mẫu IMPL_PLAN để:
   - Điền Technical Context (đánh dấu thông tin chưa rõ là "NEEDS CLARIFICATION")
   - Điền mục Constitution Check dựa trên constitution
   - Đánh giá các cổng kiểm tra (báo ERROR nếu có vi phạm chưa được giải trình)
   - Giai đoạn 0: Tạo research.md (giải quyết tất cả NEEDS CLARIFICATION)
   - Giai đoạn 1: Tạo data-model.md, contracts/, quickstart.md
   - Đánh giá lại Constitution Check sau khi hoàn tất thiết kế

## Hook bắt buộc sau khi thực thi

**Bạn PHẢI hoàn tất mục này trước khi báo cáo hoàn thành với người dùng.**

Kiểm tra xem `.specify/extensions.yml` có tồn tại ở thư mục gốc của dự án hay không.
- Nếu tệp không tồn tại, hoặc không có hook nào được đăng ký trong `hooks.after_plan`, hãy chuyển đến Báo cáo hoàn thành.
- Nếu tệp tồn tại, hãy đọc và tìm các mục trong khóa `hooks.after_plan`.
- Nếu không thể phân tích cú pháp YAML hoặc YAML không hợp lệ, không được âm thầm bỏ qua: hãy cho người dùng biết không thể đọc `.specify/extensions.yml` (kèm lỗi parser) và chưa kiểm tra hook nào, bao gồm cả các hook bắt buộc (`optional: false`) được đăng ký tại đó, sau đó tiếp tục đến Báo cáo hoàn thành.
- Loại bỏ các hook có `enabled` được đặt tường minh thành `false`. Mặc định xem các hook không có trường `enabled` là được bật.
- Với từng hook còn lại, **không** cố diễn giải hoặc đánh giá biểu thức `condition` của hook:
  - Nếu hook không có trường `condition`, hoặc trường này là null/rỗng, hãy xem hook là có thể thực thi
  - Nếu hook có `condition` không rỗng, hãy bỏ qua hook và để phần triển khai HookExecutor đánh giá điều kiện
- Khi tạo lệnh gọi từ tên lệnh của hook, hãy thay dấu chấm (`.`) bằng dấu gạch nối (`-`). Ví dụ: `speckit.git.commit` → `/speckit-git-commit`.
- Với mỗi hook có thể thực thi, xuất nội dung sau dựa trên cờ `optional`:
  - **Hook bắt buộc** (`optional: false`) — **Bạn PHẢI xuất `EXECUTE_COMMAND:` cho từng hook bắt buộc**:
    ```
    ## Hook mở rộng

    **Hook tự động**: {extension}
    Đang thực thi: `/{command}`
    EXECUTE_COMMAND: {command}
    ```
    Sau khi xuất khối trên, bạn **PHẢI** thực sự gọi hook và chờ hook hoàn tất trước khi tiếp tục. Chạy hook theo cách bạn sẽ tự chạy lệnh trong agent/phiên này (cách gọi có thể khác với mã `{command}` được hiển thị ở trên, ví dụ agent ở chế độ skills chạy lệnh dưới dạng `/skill:speckit-...` hoặc `$speckit-...`). Chỉ xuất khối đó không có nghĩa là hook đã được chạy.
  - **Hook tùy chọn** (`optional: true`):
    ```
    ## Hook mở rộng

    **Hook tùy chọn**: {extension}
    Lệnh: `/{command}`
    Mô tả: {description}

    Lời nhắc: {prompt}
    Để thực thi: `/{command}`
    ```

## Báo cáo hoàn thành

Lệnh kết thúc sau giai đoạn thiết kế 1. Báo cáo branch, đường dẫn IMPL_PLAN và các tạo phẩm đã tạo.

## Các giai đoạn

### Giai đoạn 0: Đề cương & Nghiên cứu

1. **Trích xuất các điểm chưa rõ từ Technical Context** ở trên:
   - Với mỗi mục NEEDS CLARIFICATION → tạo một tác vụ nghiên cứu
   - Với mỗi dependency → tạo một tác vụ tìm hiểu các phương pháp tốt nhất
   - Với mỗi integration → tạo một tác vụ tìm hiểu các mẫu thiết kế

2. **Tạo và điều phối các agent nghiên cứu**:

   ```text
   Với mỗi điểm chưa rõ trong Technical Context:
     Tác vụ: "Nghiên cứu {unknown} cho {feature context}"
   Với mỗi lựa chọn công nghệ:
     Tác vụ: "Tìm các phương pháp tốt nhất cho {tech} trong {domain}"
   ```

3. **Tổng hợp kết quả** trong `research.md` theo định dạng:
   - Decision: [lựa chọn đã đưa ra]
   - Rationale: [lý do lựa chọn]
   - Alternatives considered: [các phương án khác đã được đánh giá]

**Đầu ra**: research.md đã giải quyết mọi mục NEEDS CLARIFICATION

### Giai đoạn 1: Thiết kế & Hợp đồng

**Điều kiện tiên quyết:** đã hoàn tất `research.md`

1. **Trích xuất thực thể từ đặc tả tính năng** → `data-model.md`:
   - Tên thực thể, các trường, mối quan hệ
   - Quy tắc xác thực từ các yêu cầu
   - Các chuyển đổi trạng thái nếu có

2. **Định nghĩa các hợp đồng giao diện** (nếu dự án có giao diện bên ngoài) → `/contracts/`:
   - Xác định những giao diện mà dự án cung cấp cho người dùng hoặc hệ thống khác
   - Ghi lại định dạng hợp đồng phù hợp với loại dự án
   - Ví dụ: public API cho thư viện, lược đồ lệnh cho công cụ CLI, endpoint cho dịch vụ web, ngữ pháp cho parser, hợp đồng UI cho ứng dụng
   - Bỏ qua nếu dự án hoàn toàn nội bộ (script build, công cụ dùng một lần, v.v.)

3. **Tạo hướng dẫn xác thực quickstart** → `quickstart.md`:
   - Ghi lại các kịch bản xác thực có thể chạy để chứng minh tính năng hoạt động xuyên suốt
   - Bao gồm điều kiện tiên quyết, lệnh thiết lập, lệnh kiểm thử/chạy và kết quả mong đợi
   - Dùng liên kết hoặc tham chiếu đến hợp đồng và chi tiết data model thay vì lặp lại nội dung
   - Không đưa vào mã triển khai đầy đủ, phần thân model/service/controller, migration hoặc toàn bộ bộ kiểm thử
   - Giữ tài liệu này ở dạng hướng dẫn xác thực/chạy; chi tiết triển khai thuộc về `tasks.md` và giai đoạn triển khai

**Đầu ra**: data-model.md, /contracts/*, quickstart.md

## Quy tắc chính

- Dùng đường dẫn tuyệt đối cho thao tác trên hệ thống tệp; dùng đường dẫn tương đối với dự án cho các tham chiếu trong tài liệu
- Báo ERROR nếu cổng kiểm tra thất bại hoặc còn điểm cần làm rõ chưa được giải quyết

## Tiêu chí hoàn tất

- [ ] Đã thực hiện quy trình lập kế hoạch và tạo các tạo phẩm thiết kế
- [ ] Đã điều phối hoặc bỏ qua extension hook theo đúng các quy tắc trong phần Hook bắt buộc sau khi thực thi ở trên
- [ ] Đã báo cáo hoàn thành với người dùng, gồm branch, đường dẫn plan và các tạo phẩm đã tạo
