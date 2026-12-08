---
name: "speckit-specify"
description: "Tạo mới hoặc cập nhật đặc tả tính năng từ mô tả tính năng bằng ngôn ngữ tự nhiên."
compatibility: "Yêu cầu cấu trúc dự án spec-kit có thư mục .specify/"
metadata:
  author: "github-spec-kit"
  source: "templates/commands/specify.md"
  version: "1.4.8"
---


## Đầu vào của người dùng

```text
$ARGUMENTS
```

Bạn **PHẢI** xem xét đầu vào của người dùng trước khi tiếp tục (nếu đầu vào không rỗng).

## Kiểm tra trước khi thực thi

**Kiểm tra các extension hook (trước khi tạo đặc tả)**:
- Kiểm tra xem `.specify/extensions.yml` có tồn tại ở thư mục gốc của dự án hay không.
- Nếu có, hãy đọc tệp và tìm các mục trong khóa `hooks.before_specify`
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

Văn bản người dùng nhập sau `/speckit-specify` trong tin nhắn kích hoạt **chính là** mô tả tính năng. Hãy giả định rằng bạn luôn có nội dung đó trong cuộc trò chuyện này, ngay cả khi bên dưới xuất hiện nguyên văn `$ARGUMENTS`. Không yêu cầu người dùng lặp lại mô tả, trừ khi họ gửi lệnh không có nội dung.

Dựa trên mô tả tính năng đó, hãy thực hiện các bước sau:

1. **Tạo tên ngắn gọn** (2-4 từ) cho tính năng:
   - Phân tích mô tả tính năng và rút ra các từ khóa có ý nghĩa nhất
   - Tạo tên ngắn 2-4 từ thể hiện bản chất của tính năng
   - Khi có thể, dùng cấu trúc hành động-danh từ (ví dụ: "add-user-auth", "fix-payment-bug")
   - Giữ nguyên thuật ngữ kỹ thuật và từ viết tắt (OAuth2, API, JWT, v.v.)
   - Giữ tên súc tích nhưng đủ mô tả để có thể hiểu ngay tính năng
   - Ví dụ:
     - "Tôi muốn thêm xác thực người dùng" → "user-auth"
     - "Triển khai tích hợp OAuth2 cho API" → "oauth2-api-integration"
     - "Tạo bảng điều khiển phân tích dữ liệu" → "analytics-dashboard"
     - "Sửa lỗi hết thời gian chờ khi xử lý thanh toán" → "fix-payment-timeout"

2. **Tạo branch** (tùy chọn, thông qua hook):

   Nếu hook `before_specify` chạy thành công trong phần Kiểm tra trước khi thực thi ở trên, hook đó đã tạo/chuyển sang một git branch và xuất JSON có `BRANCH_NAME` cùng `FEATURE_NUM`. Hãy ghi nhận các giá trị này để tham khảo, nhưng tên branch **không** quyết định tên thư mục spec.

   Nếu người dùng cung cấp rõ `GIT_BRANCH_NAME`, hãy chuyển giá trị đó cho hook để script branch dùng chính xác giá trị ấy làm tên branch (bỏ qua mọi bước tạo tiền tố/hậu tố).

3. **Tạo thư mục tính năng cho spec**:

Specs được lưu trong thư mục mặc định `specs/`, trừ khi người dùng cung cấp rõ `SPECIFY_FEATURE_DIRECTORY`.

   **Thứ tự xác định `SPECIFY_FEATURE_DIRECTORY`**:
   1. Nếu người dùng cung cấp rõ `SPECIFY_FEATURE_DIRECTORY` (ví dụ: qua biến môi trường, đối số hoặc cấu hình), hãy dùng nguyên giá trị đó
   2. Nếu không, tự động tạo thư mục bên dưới `specs/`:
      - Kiểm tra `.specify/init-options.json` để tìm `feature_numbering` (ưu tiên) hoặc `branch_numbering` (đã lỗi thời, chỉ dùng cho di trú — sẽ bị loại bỏ trong bản phát hành tương lai)
      - Nếu là `"timestamp"`: tiền tố là `YYYYMMDD-HHMMSS` (dấu thời gian hiện tại)
      - Nếu là `"sequential"` hoặc không được đặt: tiền tố là `NNN` (số 3 chữ số tiếp theo còn khả dụng sau khi quét các thư mục hiện có trong `specs/`)
      - Tạo tên thư mục: `<prefix>-<short-name>` (ví dụ: `003-user-auth` hoặc `20260319-143022-user-auth`)
      - Đặt `SPECIFY_FEATURE_DIRECTORY` thành `specs/<directory-name>`
      - Nếu đã dùng `branch_numbering` (và không có `feature_numbering`), xuất cảnh báo một dòng: "⚠️ `branch_numbering` trong init-options.json đã lỗi thời. Đổi tên thành `feature_numbering`."

   **Tạo thư mục và tệp spec**:
   - Chạy `.specify/scripts/powershell/resolve-template.ps1 spec-template -Json` từ thư mục gốc của repository và phân tích `TEMPLATE_CONTENT` làm `spec-template` đang hoạt động. Bộ phân giải dùng chung kết hợp các ghi đè của dự án, các lớp preset và extension lên mẫu lõi, bao gồm các chiến lược `append`, `prepend` và `wrap`. Nếu thất bại, hãy dừng và báo lỗi phân giải; không tiếp tục chỉ với một lớp mẫu thành phần.
   - `mkdir -p SPECIFY_FEATURE_DIRECTORY`
   - Ghi `TEMPLATE_CONTENT` vào `SPECIFY_FEATURE_DIRECTORY/spec.md` làm nội dung khởi đầu. Không sao chép một tệp mẫu từ ổ đĩa thay thế: khi preset kết hợp `spec-template`, không có tệp đơn lẻ nào chứa toàn bộ mẫu.
   - Đặt `SPEC_FILE` thành `SPECIFY_FEATURE_DIRECTORY/spec.md`
   - Lưu đường dẫn đã phân giải vào `.specify/feature.json`:
     ```json
     {
       "feature_directory": "<resolved feature dir>"
     }
     ```
     Ghi giá trị đường dẫn thư mục đã phân giải thực tế (ví dụ: `specs/003-user-auth`), không ghi nguyên văn chuỗi `SPECIFY_FEATURE_DIRECTORY`.
     Việc này cho phép các lệnh tiếp theo (`/speckit-plan`, `/speckit-tasks`, v.v.) tìm thư mục tính năng mà không phụ thuộc vào quy ước đặt tên git branch.

   **QUAN TRỌNG**:
   - Mỗi lần gọi `/speckit-specify` chỉ được tạo một tính năng
   - Tên thư mục spec và tên git branch độc lập với nhau — chúng có thể giống nhau, nhưng đó là lựa chọn của người dùng
   - Thư mục và tệp spec luôn được tạo bởi lệnh này, không bao giờ bởi hook

4. Dùng `TEMPLATE_CONTENT` để hiểu các mục bắt buộc.

5. **NẾU TỒN TẠI**: Nạp `.specify/memory/constitution.md` để biết các nguyên tắc và ràng buộc quản trị của dự án.

6. Tuân theo quy trình thực thi sau:
    1. Phân tích mô tả của người dùng từ các đối số
       Nếu trống: ERROR "Không cung cấp mô tả tính năng"
    2. Trích xuất các khái niệm chính từ mô tả
       Xác định: tác nhân, hành động, dữ liệu, ràng buộc
    3. Với các khía cạnh chưa rõ:
       - Đưa ra phỏng đoán có căn cứ dựa trên ngữ cảnh và tiêu chuẩn ngành
       - Chỉ đánh dấu [NEEDS CLARIFICATION: specific question] nếu:
         - Lựa chọn đó ảnh hưởng đáng kể đến phạm vi tính năng hoặc trải nghiệm người dùng
         - Có nhiều cách diễn giải hợp lý với các hệ quả khác nhau
         - Không có phương án mặc định hợp lý
       - **GIỚI HẠN: Tổng cộng tối đa 3 dấu [NEEDS CLARIFICATION]**
       - Ưu tiên các điểm cần làm rõ theo mức độ ảnh hưởng: phạm vi > bảo mật/quyền riêng tư > trải nghiệm người dùng > chi tiết kỹ thuật
    4. Điền mục User Scenarios & Testing
       Nếu không xác định được luồng người dùng rõ ràng: ERROR "Không thể xác định các kịch bản người dùng"
    5. Tạo Functional Requirements
       Mỗi yêu cầu phải có thể kiểm thử
       Dùng các giá trị mặc định hợp lý cho chi tiết chưa được nêu (ghi lại giả định trong mục Assumptions)
    6. Xác định Success Criteria
       Tạo các kết quả có thể đo lường và không phụ thuộc công nghệ
       Bao gồm cả chỉ số định lượng (thời gian, hiệu năng, khối lượng) và thước đo định tính (mức độ hài lòng của người dùng, khả năng hoàn thành tác vụ)
       Mỗi tiêu chí phải có thể xác minh mà không cần chi tiết triển khai
    7. Xác định các thực thể chính (nếu có dữ liệu liên quan)
    8. Trả về: SUCCESS (spec sẵn sàng để lập kế hoạch)

7. Ghi đặc tả vào SPEC_FILE theo cấu trúc mẫu, thay placeholder bằng thông tin cụ thể rút ra từ mô tả tính năng (các đối số), đồng thời giữ nguyên thứ tự mục và tiêu đề.

8. **Xác thực chất lượng đặc tả**: Sau khi ghi bản spec ban đầu, hãy xác thực theo các tiêu chí chất lượng sau:

   a. **Tạo checklist chất lượng spec**: Tạo tệp checklist tại `SPECIFY_FEATURE_DIRECTORY/checklists/requirements.md` theo cấu trúc mẫu checklist, gồm các mục xác thực sau:

      ```markdown
      # Checklist chất lượng đặc tả: [FEATURE NAME]

      **Mục đích**: Xác thực tính đầy đủ và chất lượng của đặc tả trước khi chuyển sang lập kế hoạch
      **Ngày tạo**: [DATE]
      **Tính năng**: [Link to spec.md]

      ## Chất lượng nội dung

      - [ ] Không có chi tiết triển khai (ngôn ngữ, framework, API)
      - [ ] Tập trung vào giá trị người dùng và nhu cầu kinh doanh
      - [ ] Được viết cho các bên liên quan không chuyên về kỹ thuật
      - [ ] Đã hoàn thành tất cả các mục bắt buộc

      ## Tính đầy đủ của yêu cầu

      - [ ] Không còn dấu [NEEDS CLARIFICATION]
      - [ ] Các yêu cầu có thể kiểm thử và không mơ hồ
      - [ ] Success criteria có thể đo lường
      - [ ] Success criteria không phụ thuộc công nghệ (không có chi tiết triển khai)
      - [ ] Đã xác định mọi kịch bản nghiệm thu
      - [ ] Đã xác định các trường hợp biên
      - [ ] Phạm vi được giới hạn rõ ràng
      - [ ] Đã xác định các dependency và giả định

      ## Mức độ sẵn sàng của tính năng

      - [ ] Mọi yêu cầu chức năng đều có tiêu chí nghiệm thu rõ ràng
      - [ ] Các kịch bản người dùng bao quát những luồng chính
      - [ ] Tính năng đáp ứng các kết quả có thể đo lường được xác định trong Success Criteria
      - [ ] Không để lộ chi tiết triển khai trong đặc tả

      ## Ghi chú

      - Các mục chưa hoàn thành cần được cập nhật trong spec trước khi chạy `/speckit-clarify` hoặc `/speckit-plan`
      ```

   b. **Thực hiện kiểm tra xác thực**: Đối chiếu spec với từng mục trong checklist:
      - Với mỗi mục, xác định đạt hay không đạt
      - Ghi lại các vấn đề cụ thể tìm thấy (trích dẫn các phần liên quan trong spec)

   c. **Xử lý kết quả xác thực**:

      - **Nếu tất cả các mục đều đạt**: Đánh dấu checklist đã hoàn tất và chuyển đến mục Hook bắt buộc sau khi thực thi

      - **Nếu có mục không đạt (ngoại trừ [NEEDS CLARIFICATION])**:
        1. Liệt kê các mục không đạt và vấn đề cụ thể
        2. Cập nhật spec để xử lý từng vấn đề
        3. Chạy lại bước xác thực đến khi tất cả mục đều đạt (tối đa 3 lần)
        4. Nếu sau 3 lần vẫn còn mục không đạt, ghi lại các vấn đề còn tồn tại trong phần ghi chú của checklist và cảnh báo người dùng

      - **Nếu vẫn còn dấu [NEEDS CLARIFICATION]**:
        1. Trích xuất tất cả dấu [NEEDS CLARIFICATION: ...] từ spec
        2. **KIỂM TRA GIỚI HẠN**: Nếu có hơn 3 dấu, chỉ giữ lại 3 dấu quan trọng nhất (theo mức ảnh hưởng đến phạm vi/bảo mật/UX) và đưa ra phỏng đoán có căn cứ cho phần còn lại
        3. Với mỗi điểm cần làm rõ (tối đa 3), trình bày các lựa chọn cho người dùng theo định dạng sau:

           ```markdown
           ## Câu hỏi [N]: [Topic]

           **Ngữ cảnh**: [Quote relevant spec section]

           **Điều cần biết**: [Specific question from NEEDS CLARIFICATION marker]

           **Câu trả lời đề xuất**:

           | Lựa chọn | Câu trả lời | Hệ quả |
           |--------|--------|--------------|
           | A      | [First suggested answer] | [What this means for the feature] |
           | B      | [Second suggested answer] | [What this means for the feature] |
           | C      | [Third suggested answer] | [What this means for the feature] |
           | Tùy chỉnh | Provide your own answer | [Explain how to provide custom input] |

           **Lựa chọn của bạn**: _[Wait for user response]_
           ```

        4. **QUAN TRỌNG — Định dạng bảng**: Đảm bảo bảng Markdown được định dạng đúng:
           - Dùng khoảng cách nhất quán và căn chỉnh dấu gạch đứng
           - Mỗi ô cần có khoảng trắng bao quanh nội dung: `| Nội dung |`, không phải `|Nội dung|`
           - Dòng phân cách tiêu đề phải có ít nhất 3 dấu gạch ngang: `|--------|`
           - Kiểm tra bảng hiển thị đúng trong phần xem trước Markdown
        5. Đánh số câu hỏi tuần tự (Q1, Q2, Q3 — tối đa 3 câu)
        6. Trình bày tất cả câu hỏi cùng lúc trước khi chờ người dùng trả lời
        7. Chờ người dùng trả lời lựa chọn cho tất cả câu hỏi (ví dụ: "Q1: A, Q2: Tùy chỉnh - [chi tiết], Q3: B")
        8. Cập nhật spec bằng cách thay mỗi dấu [NEEDS CLARIFICATION] bằng câu trả lời người dùng chọn hoặc cung cấp
        9. Chạy lại bước xác thực sau khi đã giải quyết mọi điểm cần làm rõ

   d. **Cập nhật checklist**: Sau mỗi lần xác thực, cập nhật tệp checklist với trạng thái đạt/không đạt hiện tại

## Hook bắt buộc sau khi thực thi

**Bạn PHẢI hoàn tất mục này trước khi báo cáo hoàn thành với người dùng.**

Kiểm tra xem `.specify/extensions.yml` có tồn tại ở thư mục gốc của dự án hay không.
- Nếu tệp không tồn tại, hoặc không có hook nào được đăng ký trong `hooks.after_specify`, hãy chuyển đến Báo cáo hoàn thành.
- Nếu tệp tồn tại, hãy đọc và tìm các mục trong khóa `hooks.after_specify`.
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

Báo cáo hoàn thành với người dùng, gồm:
- `SPECIFY_FEATURE_DIRECTORY` — đường dẫn thư mục tính năng
- `SPEC_FILE` — đường dẫn tệp spec
- Tóm tắt kết quả checklist
- Mức độ sẵn sàng cho giai đoạn tiếp theo (`/speckit-clarify` hoặc `/speckit-plan`)

**LƯU Ý:** Việc tạo branch do hook `before_specify` (git extension) xử lý. Việc tạo thư mục và tệp spec luôn do lệnh lõi này xử lý.

## Hướng dẫn nhanh

- Tập trung vào **NGƯỜI DÙNG cần gì** và **TẠI SAO**.
- Tránh mô tả CÁCH triển khai (không nêu tech stack, API, cấu trúc mã).
- Viết cho các bên liên quan về nghiệp vụ, không phải cho nhà phát triển.
- KHÔNG tạo checklist nhúng trong spec. Việc đó sẽ do một lệnh riêng thực hiện.

### Yêu cầu đối với các mục

- **Các mục bắt buộc**: Phải được hoàn thành cho mọi tính năng
- **Các mục tùy chọn**: Chỉ đưa vào khi phù hợp với tính năng
- Nếu một mục không áp dụng, hãy xóa hoàn toàn (không để lại "N/A")

### Khi tạo nội dung bằng AI

Khi tạo spec này từ lời nhắc của người dùng:

1. **Đưa ra phỏng đoán có căn cứ**: Dùng ngữ cảnh, tiêu chuẩn ngành và các mẫu phổ biến để lấp các khoảng trống
2. **Ghi lại giả định**: Ghi các giá trị mặc định hợp lý trong mục Assumptions
3. **Giới hạn các điểm cần làm rõ**: Tối đa 3 dấu [NEEDS CLARIFICATION] — chỉ dùng cho các quyết định quan trọng:
   - Ảnh hưởng đáng kể đến phạm vi tính năng hoặc trải nghiệm người dùng
   - Có nhiều cách diễn giải hợp lý với các hệ quả khác nhau
   - Không có phương án mặc định hợp lý
4. **Ưu tiên các điểm cần làm rõ**: phạm vi > bảo mật/quyền riêng tư > trải nghiệm người dùng > chi tiết kỹ thuật
5. **Suy nghĩ như người kiểm thử**: Mọi yêu cầu mơ hồ phải không đạt mục checklist "có thể kiểm thử và không mơ hồ"
6. **Các chủ đề thường cần làm rõ** (chỉ khi không có phương án mặc định hợp lý):
   - Phạm vi và ranh giới tính năng (bao gồm/loại trừ các trường hợp sử dụng cụ thể)
   - Loại người dùng và quyền hạn (nếu có thể có nhiều cách diễn giải mâu thuẫn)
   - Yêu cầu về bảo mật/tuân thủ (khi có ý nghĩa pháp lý/tài chính)

**Ví dụ về các giá trị mặc định hợp lý** (không cần hỏi về các nội dung này):

- Lưu giữ dữ liệu: Các thông lệ tiêu chuẩn ngành trong lĩnh vực tương ứng
- Mục tiêu hiệu năng: Kỳ vọng thông thường đối với ứng dụng web/di động nếu không có yêu cầu khác
- Xử lý lỗi: Thông báo thân thiện với người dùng và phương án dự phòng phù hợp
- Phương thức xác thực: Dựa trên session tiêu chuẩn hoặc OAuth2 cho ứng dụng web
- Mẫu tích hợp: Dùng mẫu phù hợp với dự án (REST/GraphQL cho dịch vụ web, lời gọi hàm cho thư viện, đối số CLI cho công cụ, v.v.)

### Hướng dẫn về Success Criteria

Success criteria phải:

1. **Có thể đo lường**: Bao gồm các chỉ số cụ thể (thời gian, tỷ lệ phần trăm, số lượng, tần suất)
2. **Không phụ thuộc công nghệ**: Không đề cập framework, ngôn ngữ, cơ sở dữ liệu hoặc công cụ
3. **Tập trung vào người dùng**: Mô tả kết quả từ góc nhìn người dùng/nghiệp vụ, không phải nội bộ hệ thống
4. **Có thể xác minh**: Có thể kiểm thử/xác thực mà không cần biết chi tiết triển khai

**Ví dụ tốt**:

- "Người dùng có thể hoàn tất thanh toán trong chưa đến 3 phút"
- "Hệ thống hỗ trợ 10.000 người dùng đồng thời"
- "95% lượt tìm kiếm trả về kết quả trong chưa đến 1 giây"
- "Tỷ lệ hoàn thành tác vụ tăng 40%"

**Ví dụ chưa tốt** (tập trung vào triển khai):

- "Thời gian phản hồi API dưới 200ms" (quá kỹ thuật, hãy dùng "Người dùng thấy kết quả ngay lập tức")
- "Cơ sở dữ liệu xử lý được 1000 TPS" (chi tiết triển khai, hãy dùng chỉ số hướng đến người dùng)
- "Các component React render hiệu quả" (phụ thuộc framework)
- "Tỷ lệ cache hit của Redis trên 80%" (phụ thuộc công nghệ)

## Tiêu chí hoàn tất

- [ ] Đã ghi đặc tả vào `SPEC_FILE` và xác thực theo checklist chất lượng
- [ ] Đã điều phối hoặc bỏ qua extension hook theo đúng các quy tắc trong phần Hook bắt buộc sau khi thực thi ở trên
- [ ] Đã báo cáo hoàn thành với người dùng, gồm thư mục tính năng, đường dẫn tệp spec và kết quả checklist
