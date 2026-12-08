---
name: "speckit-tasks"
description: "Tạo tasks.md có thể thực thi và được sắp xếp theo thứ tự phụ thuộc cho tính năng dựa trên các tài liệu thiết kế hiện có."
compatibility: "Yêu cầu cấu trúc dự án spec-kit có thư mục .specify/"
metadata:
  author: "github-spec-kit"
  source: "templates/commands/tasks.md"
  version: "1.4.8"
---


## Đầu vào của người dùng

```text
$ARGUMENTS
```

Bạn **PHẢI** xem xét đầu vào của người dùng trước khi tiếp tục (nếu đầu vào không rỗng).

## Kiểm tra trước khi thực thi

**Kiểm tra các extension hook (trước khi tạo tasks)**:
- Kiểm tra xem `.specify/extensions.yml` có tồn tại ở thư mục gốc của dự án hay không.
- Nếu có, hãy đọc tệp và tìm các mục trong khóa `hooks.before_tasks`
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

1. **Thiết lập**: Chạy `.specify/scripts/powershell/setup-tasks.ps1 -Json` từ thư mục gốc của repo và phân tích FEATURE_DIR, TASKS_TEMPLATE_CONTENT, TASKS_TEMPLATE cùng danh sách AVAILABLE_DOCS. `FEATURE_DIR` và `TASKS_TEMPLATE` phải là đường dẫn tuyệt đối nếu được cung cấp. `AVAILABLE_DOCS` là danh sách tên tài liệu/đường dẫn tương đối khả dụng trong `FEATURE_DIR` (ví dụ `research.md` hoặc `contracts/`). Với dấu nháy đơn trong đối số như "I'm Groot", hãy dùng cú pháp escape: ví dụ 'I'\''m Groot' (hoặc dùng dấu nháy kép nếu có thể: "I'm Groot").

2. **Nạp tài liệu thiết kế**: Đọc từ FEATURE_DIR:
   - **Bắt buộc**: plan.md (tech stack, thư viện, cấu trúc), spec.md (user story kèm mức độ ưu tiên)
   - **Tùy chọn**: data-model.md (thực thể), contracts/ (hợp đồng giao diện), research.md (quyết định), quickstart.md (kịch bản kiểm thử)
   - **NẾU TỒN TẠI**: Nạp `.specify/memory/constitution.md` để biết các nguyên tắc và ràng buộc quản trị của dự án
   - Lưu ý: Không phải dự án nào cũng có đầy đủ mọi tài liệu. Hãy tạo tasks dựa trên những tài liệu hiện có.

3. **Thực hiện quy trình tạo tasks**:
   - Nạp plan.md và trích xuất tech stack, thư viện, cấu trúc dự án
   - Nạp spec.md và trích xuất user story cùng mức độ ưu tiên (P1, P2, P3, v.v.)
   - Nếu có data-model.md: Trích xuất thực thể và các trường có ràng buộc, bao gồm cả ràng buộc được mã hóa trong kiểu trường, rồi ánh xạ chúng vào user story
   - Nếu có contracts/: Ánh xạ hợp đồng giao diện vào user story
   - Nếu có research.md: Trích xuất các quyết định để tạo tác vụ thiết lập
   - Tạo tasks được sắp xếp theo user story (xem Quy tắc tạo tasks bên dưới)
   - Tạo đồ thị phụ thuộc thể hiện thứ tự hoàn thành user story
   - Tạo ví dụ thực thi song song cho từng user story
   - Xác thực tính đầy đủ của tasks (mỗi user story có đủ tác vụ cần thiết và có thể kiểm thử độc lập)
   - Nếu data-model.md có các trường bị ràng buộc: Xác minh mỗi trường bị ràng buộc đều có trích dẫn rõ ràng, có thể đối chiếu đến `data-model.md` và `Entity.field` tương ứng trong ít nhất một tác vụ triển khai; sửa các trích dẫn còn thiếu hoặc chưa thể đối chiếu trước khi trả về tasks.md

4. **Tạo tasks.md**: Dùng TASKS_TEMPLATE_CONTENT (từ đầu ra JSON ở trên) làm cấu trúc. Để tương thích với các script thiết lập cũ không cung cấp TASKS_TEMPLATE_CONTENT, hãy đọc TASKS_TEMPLATE. Điền các nội dung sau:
   - Tên tính năng chính xác lấy từ plan.md
   - Giai đoạn 1: Các tác vụ thiết lập (khởi tạo dự án)
   - Giai đoạn 2: Các tác vụ nền tảng (điều kiện tiên quyết chặn mọi user story)
   - Giai đoạn 3 trở đi: Mỗi user story một giai đoạn (theo thứ tự ưu tiên trong spec.md)
   - Mỗi giai đoạn gồm: mục tiêu story, tiêu chí kiểm thử độc lập, các bài kiểm thử (nếu được yêu cầu), tác vụ triển khai
   - Giai đoạn cuối: Hoàn thiện và các mối quan tâm xuyên suốt
   - Mọi tác vụ phải tuân theo định dạng checklist nghiêm ngặt (xem Quy tắc tạo tasks bên dưới)
   - Đường dẫn tệp rõ ràng cho từng tác vụ
   - Mục Dependencies thể hiện thứ tự hoàn thành các story
   - Ví dụ thực thi song song cho từng story
   - Mục chiến lược triển khai (MVP trước, bàn giao tăng dần)

## Hook bắt buộc sau khi thực thi

**Bạn PHẢI hoàn tất mục này trước khi báo cáo hoàn thành với người dùng.**

Kiểm tra xem `.specify/extensions.yml` có tồn tại ở thư mục gốc của dự án hay không.
- Nếu tệp không tồn tại, hoặc không có hook nào được đăng ký trong `hooks.after_tasks`, hãy chuyển đến Báo cáo hoàn thành.
- Nếu tệp tồn tại, hãy đọc và tìm các mục trong khóa `hooks.after_tasks`.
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

Xuất đường dẫn đến tasks.md đã tạo và bản tóm tắt gồm:
- Tổng số tác vụ
- Số tác vụ cho mỗi user story
- Các cơ hội thực thi song song đã xác định
- Tiêu chí kiểm thử độc lập cho từng story
- Phạm vi MVP đề xuất (thường chỉ gồm User Story 1)
- Xác thực định dạng: Xác nhận TẤT CẢ tác vụ tuân theo định dạng checklist (checkbox, ID, nhãn, đường dẫn tệp)

Ngữ cảnh để tạo tasks: $ARGUMENTS

tasks.md phải có thể được thực thi ngay — mỗi tác vụ phải đủ cụ thể để LLM hoàn thành mà không cần ngữ cảnh nào ngoài các tài liệu thiết kế của tính năng. Không cần sao chép các tài liệu đó vào mô tả tác vụ.

## Quy tắc tạo tasks

**QUAN TRỌNG**: Tasks PHẢI được sắp xếp theo user story để cho phép triển khai và kiểm thử độc lập.

**Kiểm thử là TÙY CHỌN**: Chỉ tạo tác vụ kiểm thử nếu đặc tả tính năng yêu cầu rõ ràng hoặc người dùng yêu cầu cách tiếp cận TDD.

### Định dạng checklist (BẮT BUỘC)

Mọi tác vụ PHẢI tuân thủ nghiêm ngặt định dạng sau:

```text
- [ ] [TaskID] [P?] [Story?] Mô tả kèm đường dẫn tệp
```

**Các thành phần định dạng**:

1. **Checkbox**: LUÔN bắt đầu bằng `- [ ]` (checkbox Markdown)
2. **Task ID**: Số thứ tự (T001, T002, T003...) theo thứ tự thực thi
3. **Nhãn [P]**: CHỈ thêm nếu tác vụ có thể chạy song song (sửa các tệp khác nhau, không phụ thuộc vào tác vụ chưa hoàn tất)
4. **Nhãn [Story]**: BẮT BUỘC chỉ với tác vụ thuộc giai đoạn user story
   - Định dạng: [US1], [US2], [US3], v.v. (ánh xạ đến user story trong spec.md)
   - Giai đoạn thiết lập: KHÔNG có nhãn story
   - Giai đoạn nền tảng: KHÔNG có nhãn story
   - Các giai đoạn User Story: PHẢI có nhãn story
   - Giai đoạn hoàn thiện: KHÔNG có nhãn story
5. **Mô tả**: Hành động rõ ràng kèm đường dẫn tệp chính xác

**Ví dụ**:

- ✅ ĐÚNG: `- [ ] T001 Tạo cấu trúc dự án theo implementation plan`
- ✅ ĐÚNG: `- [ ] T005 [P] Triển khai middleware xác thực trong src/middleware/auth.py`
- ✅ ĐÚNG: `- [ ] T012 [P] [US1] Tạo model User trong src/models/user.py`
- ✅ ĐÚNG: `- [ ] T014 [US1] Triển khai UserService trong src/services/user_service.py`
- ❌ SAI: `- [ ] Tạo model User` (thiếu ID và nhãn Story)
- ❌ SAI: `T001 [US1] Tạo model` (thiếu checkbox)
- ❌ SAI: `- [ ] [US1] Tạo model User` (thiếu Task ID)
- ❌ SAI: `- [ ] T001 [US1] Tạo model` (thiếu đường dẫn tệp)

### Tổ chức tasks

1. **Theo User Stories (spec.md)** — CÁCH TỔ CHỨC CHÍNH:
   - Mỗi user story (P1, P2, P3...) có một giai đoạn riêng
   - Ánh xạ mọi thành phần liên quan vào story tương ứng:
     - Các model cần cho story đó
     - Các service cần cho story đó
     - Các giao diện/UI cần cho story đó
     - Nếu được yêu cầu kiểm thử: các bài kiểm thử riêng cho story đó
   - Đánh dấu các phụ thuộc giữa story (hầu hết story nên độc lập)

2. **Theo Contracts**:
   - Ánh xạ từng hợp đồng giao diện → user story mà hợp đồng phục vụ
   - Nếu được yêu cầu kiểm thử: Với mỗi hợp đồng giao diện, tạo một tác vụ kiểm thử hợp đồng [P] trước khi triển khai trong giai đoạn của story đó

3. **Theo Data Model**:
   - Ánh xạ từng thực thể vào (các) user story cần thực thể đó
   - Nếu một thực thể phục vụ nhiều story: Đặt thực thể trong story xuất hiện sớm nhất hoặc giai đoạn Setup
   - Quan hệ → tác vụ ở lớp service trong giai đoạn story phù hợp
   - data-model.md là nguồn chuẩn cho các ràng buộc trường (độ dài tối đa/tối thiểu, nullable/bắt buộc, giá trị enum, quy tắc xác thực), bao gồm cả ràng buộc được mã hóa trong kiểu trường
   - Trích dẫn tường minh từng trường bị ràng buộc trong mô tả tác vụ triển khai bằng `data-model.md` và `Entity.field` chính xác của trường đó; có thể dùng văn bản thuần hoặc liên kết miễn là không gây nhầm lẫn. Một tác vụ triển khai dùng chung có thể trích dẫn nhiều trường
   - Liên kết tường minh mỗi trường được trích dẫn với định nghĩa chuẩn của trường đó. Việc nhắc đến một trường ở nơi khác trong tác vụ không được xem là trích dẫn chỉ vì các trường khác trong tác vụ có trích dẫn data-model.md
   - Dùng trích dẫn thay vì lặp lại nội dung ràng buộc. Không yêu cầu sao chép nguyên văn các ràng buộc vào tasks.md. Không nhắc lại các ràng buộc không thay đổi; chỉ nêu ràng buộc khi tác vụ bổ sung hoặc thu hẹp quy tắc chuẩn, đồng thời xác định rõ nội dung bổ sung hoặc thu hẹp dành riêng cho tác vụ đó. Các ràng buộc riêng của tác vụ KHÔNG ĐƯỢC mâu thuẫn với định nghĩa trường chuẩn

4. **Theo Setup/Infrastructure**:
   - Hạ tầng dùng chung → giai đoạn Setup (Phase 1)
   - Tác vụ nền tảng/chặn → giai đoạn Foundational (Phase 2)
   - Thiết lập riêng cho story → đặt trong giai đoạn của story đó

### Cấu trúc giai đoạn

- **Phase 1**: Setup (khởi tạo dự án)
- **Phase 2**: Foundational (các điều kiện tiên quyết chặn — PHẢI hoàn tất trước các user story)
- **Phase 3 trở đi**: User Story theo thứ tự ưu tiên (P1, P2, P3...)
  - Trong mỗi story: Tests (nếu được yêu cầu) → Models → Services → Endpoints → Integration
  - Mỗi giai đoạn nên là một phần tăng dần hoàn chỉnh, có thể kiểm thử độc lập
- **Giai đoạn cuối**: Hoàn thiện & Các mối quan tâm xuyên suốt

## Tiêu chí hoàn tất

- [ ] Đã tạo tasks.md với đầy đủ giai đoạn, task ID và đường dẫn tệp
- [ ] Đã điều phối hoặc bỏ qua extension hook theo đúng các quy tắc trong phần Hook bắt buộc sau khi thực thi ở trên
- [ ] Đã báo cáo hoàn thành với người dùng, gồm số lượng tác vụ, phân bổ theo story và phạm vi MVP
