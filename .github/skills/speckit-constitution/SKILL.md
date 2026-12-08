---
name: "speckit-constitution"
description: "Tạo mới hoặc cập nhật hiến chương dự án từ các nguyên tắc do người dùng cung cấp hoặc nhập tương tác."
compatibility: "Yêu cầu cấu trúc dự án spec-kit có thư mục .specify/."
metadata:
  author: "github-spec-kit"
  source: "templates/commands/constitution.md"
  version: "1.4.8"
---


## Đầu vào của người dùng

```text
$ARGUMENTS
```

Bạn **PHẢI** xem xét đầu vào của người dùng trước khi tiếp tục (nếu đầu vào không rỗng).

## Giới hạn phạm vi

Phạm vi công việc của lệnh này chỉ giới hạn ở việc cập nhật chính hiến chương dự án. Các mẫu
và lệnh phụ thuộc sẽ đọc hiến chương khi chạy và không được chỉnh sửa tại đây.

- Phân loại từng phần trong đầu vào của người dùng thành nội dung hiến chương hoặc ý định riêng
  không thuộc phạm vi quản trị.
- Nếu đầu vào bao gồm yêu cầu triển khai tính năng, tạo mã, tái cấu trúc, xây dựng hoặc triển khai
  phần mềm, bạn **KHÔNG ĐƯỢC** thực hiện chúng. Thay vào đó, hãy ghi nhận chúng thành các ý định
  được hoãn lại.
- Bạn **KHÔNG ĐƯỢC** tạo, sửa đổi hoặc xóa các tệp mã nguồn ứng dụng, tuyến tính năng,
  thành phần, kiểm thử, tệp triển khai hay hiện vật khác không liên quan đến quy trình hiến chương.
- Nếu không rõ một chỉ thị có phải là nội dung hiến chương hay không, hãy yêu cầu làm rõ trước khi
  thay đổi.
- Sau khi cập nhật hiến chương, hãy thêm phần `Next Actions` cho mỗi ý định được hoãn lại. Liệt kê
  ý định ban đầu và đề xuất lệnh Spec Kit phù hợp để tiếp tục, chẳng hạn `/speckit-specify`,
  nhưng không gọi lệnh đó.
- Nếu không có ý định nào nằm ngoài phạm vi quản trị, hãy bỏ phần `Next Actions`.

## Kiểm tra trước khi thực thi

**Kiểm tra các hook mở rộng (trước khi cập nhật hiến chương)**:
- Kiểm tra xem `.specify/extensions.yml` có tồn tại ở thư mục gốc của dự án hay không.
- Nếu có, hãy đọc tệp đó và tìm các mục trong khóa `hooks.before_constitution`.
- Nếu không thể phân tích cú pháp YAML hoặc tệp không hợp lệ, đừng âm thầm bỏ qua: hãy cho người dùng
  biết không thể đọc `.specify/extensions.yml` (bao gồm lỗi phân tích cú pháp) và không hook nào
  được kiểm tra, kể cả các hook bắt buộc (`optional: false`) được đăng ký tại đó; sau đó tiếp tục
  như bình thường.
- Loại bỏ các hook có `enabled` được đặt rõ ràng thành `false`. Mặc định xem hook không có trường
  `enabled` là được bật.
- Với mỗi hook còn lại, **không** cố diễn giải hoặc đánh giá biểu thức `condition` của hook:
  - Nếu hook không có trường `condition`, hoặc trường này là null/rỗng, hãy xem hook là có thể thực thi.
  - Nếu hook có `condition` không rỗng, hãy bỏ qua hook đó và để phần triển khai HookExecutor đánh
    giá điều kiện.
- Khi tạo lệnh gọi từ tên lệnh của hook, hãy thay dấu chấm (`.`) bằng dấu gạch nối (`-`). Ví dụ,
  `speckit.git.commit` → `/speckit-git-commit`.
- Với mỗi hook có thể thực thi, hãy xuất nội dung sau tùy theo cờ `optional`:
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

    Chờ kết quả của lệnh hook trước khi tiếp tục đến phần Quy trình.
    ```
    Sau khi xuất khối trên, bạn PHẢI thực sự gọi hook và đợi hook chạy xong rồi mới tiếp tục. Hãy
    chạy hook theo cách bạn sẽ tự chạy lệnh đó trong agent/phiên này (cách gọi có thể khác với mã
    `{command}` hiển thị ở trên, ví dụ agent ở chế độ skills có thể chạy dưới dạng
    `/skill:speckit-...` hoặc `$speckit-...`). Chỉ xuất khối trên không có nghĩa là hook đã được chạy.
- Nếu không có hook nào được đăng ký hoặc `.specify/extensions.yml` không tồn tại, hãy âm thầm bỏ qua.

## Quy trình

Bạn đang cập nhật hiến chương dự án tại `.specify/memory/constitution.md`. Khung hiến chương đang
được sử dụng sẽ được phân giải tại thời điểm chạy lệnh từ `constitution-template`, thông qua ngăn
xếp phân giải preset/mẫu của Spec Kit.

Thực hiện theo quy trình sau:

1. Chạy `.specify/scripts/powershell/resolve-template.ps1 constitution-template -Json` từ thư mục
   gốc của repository và phân tích `TEMPLATE_CONTENT` làm mẫu đang được sử dụng.
   - Bộ phân giải dùng chung áp dụng các ghi đè của dự án, kết hợp các lớp preset và lớp mở rộng
     trước khi dùng mẫu lõi dự phòng. Lệnh này PHẢI chạy thành công trước khi tiếp tục.
   - Nếu thất bại, hãy dừng lại và báo lỗi phân giải; không tiếp tục chỉ với một lớp mẫu thành phần.
   - Nếu `.specify/memory/constitution.md` tồn tại, hãy tải tệp đó làm nguồn chứa các giá trị và sửa
     đổi hiện hành dành riêng cho dự án. Khi áp dụng khung vừa phân giải, hãy giữ lại thông tin vẫn
     còn phù hợp.
   - Nếu tệp không tồn tại, hãy dùng mẫu đã phân giải làm tài liệu ban đầu.
   - Không ghi ngược vào bất kỳ lớp mẫu nào được quản lý phiên bản.
   - Xác định mọi token giữ chỗ có dạng `[ALL_CAPS_IDENTIFIER]`.
   **QUAN TRỌNG**: Người dùng có thể yêu cầu ít hoặc nhiều nguyên tắc hơn số lượng trong mẫu. Nếu
   người dùng nêu số lượng, hãy tuân theo số đó và bám theo mẫu tổng quát. Bạn sẽ cập nhật tài liệu
   cho phù hợp.

2. Thu thập hoặc suy ra giá trị cho các token giữ chỗ:
   - Nếu đầu vào của người dùng (cuộc hội thoại) cung cấp giá trị, hãy dùng giá trị đó.
   - Nếu không, hãy suy luận từ ngữ cảnh hiện có trong repository (README, tài liệu, các phiên bản
     hiến chương trước nếu được nhúng trong đó).
   - Với ngày quản trị: `RATIFICATION_DATE` là ngày thông qua ban đầu (nếu không biết, hãy hỏi hoặc
     đánh dấu TODO); `LAST_AMENDED_DATE` là ngày hiện tại nếu có thay đổi, nếu không thì giữ nguyên
     ngày trước đó.
   - `CONSTITUTION_VERSION` phải tăng theo quy tắc semantic versioning:
     - MAJOR: Các thay đổi không tương thích ngược trong quản trị, hoặc xóa/định nghĩa lại nguyên tắc.
     - MINOR: Thêm nguyên tắc/mục mới hoặc mở rộng đáng kể hướng dẫn.
     - PATCH: Làm rõ, chỉnh sửa câu chữ, sửa lỗi đánh máy hoặc tinh chỉnh không làm thay đổi ý nghĩa.
   - Nếu chưa rõ cần tăng phiên bản ở mức nào, hãy đề xuất lý do trước khi hoàn tất.

3. Soạn nội dung hiến chương đã cập nhật theo cấu trúc bắt buộc của mẫu đã phân giải:
   - Thay mọi token giữ chỗ bằng văn bản cụ thể (không để lại token trong ngoặc vuông, trừ các vị trí
     trong mẫu mà dự án chủ ý giữ lại và chưa định nghĩa—hãy giải thích rõ từng vị trí như vậy).
   - Giữ nguyên cấp bậc tiêu đề. Có thể xóa chú thích sau khi đã thay thế, trừ khi chúng vẫn cung cấp
     hướng dẫn làm rõ.
   - Đảm bảo mỗi mục Nguyên tắc có một dòng tên ngắn gọn, một đoạn văn (hoặc danh sách gạch đầu dòng)
     nêu các quy tắc không thể thỏa hiệp, và lý do rõ ràng nếu lý do đó không hiển nhiên.
   - Đảm bảo mục Governance nêu quy trình sửa đổi, chính sách phiên bản và kỳ vọng về việc rà soát
     tuân thủ.

4. Sau khi cập nhật, tạo Sync Impact Report dưới dạng chú thích HTML ở đầu tệp hiến chương.
   Báo cáo này là nội dung nháp tạm thời để con người rà soát sửa đổi, không phải nội dung quản trị;
   dự kiến sẽ xóa báo cáo trước khi commit tệp hiến chương đã sửa đổi.
   - Thay đổi phiên bản: cũ → mới
   - Liệt kê các nguyên tắc đã sửa đổi (tiêu đề cũ → tiêu đề mới nếu đổi tên)
   - Các mục được thêm
   - Các mục bị xóa
   - TODO cần theo dõi nếu có token giữ chỗ được cố ý hoãn lại.

5. Xác thực trước khi xuất kết quả cuối:
   - Không còn token trong ngoặc vuông nào chưa được giải thích.
   - Dòng phiên bản khớp với báo cáo.
   - Ngày tháng theo định dạng ISO YYYY-MM-DD.
   - Các nguyên tắc phải ở dạng khẳng định, có thể kiểm chứng và tránh ngôn từ mơ hồ ("should" →
     thay bằng MUST/SHOULD kèm lý do khi phù hợp).

6. Ghi đè hiến chương đã hoàn tất vào `.specify/memory/constitution.md`.

7. Xuất bản tóm tắt cuối cùng cho người dùng, gồm:
   - Phiên bản mới và lý do tăng phiên bản.
   - Mọi token giữ chỗ TODO hoặc mục được hoãn lại cần theo dõi thủ công.
   - Commit message được đề xuất (ví dụ: `docs: amend constitution to vX.Y.Z (principle additions + governance update)`).
   - Phần `Next Actions` cho mọi ý định ngoài phạm vi quản trị đã được hoãn lại.

Yêu cầu về định dạng và phong cách:

- Dùng chính xác các tiêu đề Markdown như trong mẫu (không hạ hoặc nâng cấp tiêu đề).
- Ngắt dòng các phần giải thích dài để dễ đọc (lý tưởng là dưới 100 ký tự), nhưng không ép ngắt
  theo cách gây khó đọc.
- Giữ một dòng trống giữa các mục.
- Tránh khoảng trắng ở cuối dòng.

Nếu người dùng chỉ cung cấp cập nhật một phần (ví dụ: chỉ sửa đổi một nguyên tắc), vẫn thực hiện
các bước xác thực và quyết định phiên bản.

Nếu thiếu thông tin quan trọng (ví dụ: thực sự không biết ngày thông qua), hãy chèn
`TODO(<FIELD_NAME>): explanation` và liệt kê trong Sync Impact Report ở phần mục được hoãn lại.

Chỉ ghi vào `.specify/memory/constitution.md`; không tạo hoặc sửa đổi các tệp nguồn của mẫu.

## Kiểm tra sau khi thực thi

**Kiểm tra các hook mở rộng (sau khi cập nhật hiến chương)**:
Kiểm tra xem `.specify/extensions.yml` có tồn tại ở thư mục gốc của dự án hay không.
- Nếu có, hãy đọc tệp đó và tìm các mục trong khóa `hooks.after_constitution`.
- Nếu không thể phân tích cú pháp YAML hoặc tệp không hợp lệ, đừng âm thầm bỏ qua: hãy cho người dùng
  biết không thể đọc `.specify/extensions.yml` (bao gồm lỗi phân tích cú pháp) và không hook nào
  được kiểm tra, kể cả các hook bắt buộc (`optional: false`) được đăng ký tại đó; sau đó tiếp tục
  như bình thường.
- Loại bỏ các hook có `enabled` được đặt rõ ràng thành `false`. Mặc định xem hook không có trường
  `enabled` là được bật.
- Với mỗi hook còn lại, **không** cố diễn giải hoặc đánh giá biểu thức `condition` của hook:
  - Nếu hook không có trường `condition`, hoặc trường này là null/rỗng, hãy xem hook là có thể thực thi.
  - Nếu hook có `condition` không rỗng, hãy bỏ qua hook đó và để phần triển khai HookExecutor đánh
    giá điều kiện.
- Khi tạo lệnh gọi từ tên lệnh của hook, hãy thay dấu chấm (`.`) bằng dấu gạch nối (`-`). Ví dụ,
  `speckit.git.commit` → `/speckit-git-commit`.
- Với mỗi hook có thể thực thi, hãy xuất nội dung sau tùy theo cờ `optional`:
  - **Hook tùy chọn** (`optional: true`):
    ```
    ## Hook mở rộng

    **Hook tùy chọn**: {extension}
    Lệnh: `/{command}`
    Mô tả: {description}

    Lời nhắc: {prompt}
    Để thực thi: `/{command}`
    ```
  - **Hook bắt buộc** (`optional: false`):
    ```
    ## Hook mở rộng

    **Hook tự động**: {extension}
    Đang thực thi: `/{command}`
    EXECUTE_COMMAND: {command}
    ```
    Sau khi xuất khối trên, bạn PHẢI thực sự gọi hook và đợi hook chạy xong rồi mới tiếp tục. Hãy
    chạy hook theo cách bạn sẽ tự chạy lệnh đó trong agent/phiên này (cách gọi có thể khác với mã
    `{command}` hiển thị ở trên, ví dụ agent ở chế độ skills có thể chạy dưới dạng
    `/skill:speckit-...` hoặc `$speckit-...`). Chỉ xuất khối trên không có nghĩa là hook đã được chạy.
- Nếu không có hook nào được đăng ký hoặc `.specify/extensions.yml` không tồn tại, hãy âm thầm bỏ qua.
