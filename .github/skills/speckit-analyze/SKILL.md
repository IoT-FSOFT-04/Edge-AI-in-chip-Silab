---
name: "speckit-analyze"
description: "Phân tích tính nhất quán và chất lượng giữa các tài liệu spec.md, plan.md và tasks.md theo cách không phá hủy, sau khi tạo tasks."
compatibility: "Yêu cầu cấu trúc dự án spec-kit có thư mục .specify/"
metadata:
  author: "github-spec-kit"
  source: "templates/commands/analyze.md"
  version: "1.4.8"
---


## Nội dung người dùng nhập

```text
$ARGUMENTS
```

Bạn **PHẢI** xem xét nội dung người dùng nhập trước khi tiếp tục (nếu không để trống).

## Kiểm tra trước khi thực thi

**Kiểm tra các hook mở rộng (trước khi phân tích)**:
- Kiểm tra xem `.specify/extensions.yml` có tồn tại ở thư mục gốc của dự án hay không.
- Nếu có, đọc tệp và tìm các mục trong khóa `hooks.before_analyze`.
- Nếu không thể phân tích cú pháp YAML hoặc YAML không hợp lệ, không được âm thầm bỏ qua: hãy cho người dùng biết không thể đọc `.specify/extensions.yml` (bao gồm lỗi phân tích cú pháp) và chưa kiểm tra hook nào, kể cả các hook bắt buộc (`optional: false`) được đăng ký tại đó; sau đó tiếp tục như bình thường.
- Loại bỏ các hook có `enabled` được đặt rõ ràng thành `false`. Mặc định xem hook không có trường `enabled` là được bật.
- Với mỗi hook còn lại, **không** diễn giải hoặc đánh giá biểu thức `condition` của hook:
  - Nếu hook không có trường `condition`, hoặc trường này là null/rỗng, xem hook là có thể thực thi.
  - Nếu hook định nghĩa `condition` không rỗng, bỏ qua hook và để phần triển khai HookExecutor đánh giá điều kiện.
- Khi tạo lệnh gọi từ tên lệnh của hook, thay dấu chấm (`.`) bằng dấu gạch nối (`-`). Ví dụ: `speckit.git.commit` → `/speckit-git-commit`.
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

    Chờ kết quả của lệnh hook trước khi tiếp tục đến Mục tiêu.
    ```
    Sau khi xuất khối trên, bạn PHẢI thực sự gọi hook và chờ hook hoàn tất rồi mới tiếp tục. Hãy chạy theo cách bạn sẽ tự chạy lệnh đó trong agent/phiên này (cách gọi có thể khác mã `{command}` nguyên văn ở trên, ví dụ agent ở chế độ skills chạy lệnh dưới dạng `/skill:speckit-...` hoặc `$speckit-...`). Chỉ xuất khối trên không có nghĩa là hook đã được chạy.
- Nếu không có hook nào được đăng ký hoặc `.specify/extensions.yml` không tồn tại, hãy âm thầm bỏ qua.

## Mục tiêu

Trước khi triển khai, hãy xác định các điểm không nhất quán, trùng lặp, mơ hồ và chưa được đặc tả đầy đủ giữa ba tài liệu cốt lõi (`spec.md`, `plan.md`, `tasks.md`). Khi có `data-model.md`, hãy kiểm tra thêm việc các tác vụ trích dẫn trường bị ràng buộc và tính nhất quán của các ràng buộc so với tài liệu này. Chỉ được chạy lệnh này sau khi `/speckit-tasks` đã tạo thành công tệp `tasks.md` hoàn chỉnh.

## Ràng buộc vận hành

**CHỈ ĐỌC NGHIÊM NGẶT**: **Không** sửa đổi bất kỳ tệp nào. Xuất báo cáo phân tích có cấu trúc. Có thể đề xuất kế hoạch khắc phục tùy chọn (người dùng phải chấp thuận rõ ràng trước khi tự gọi bất kỳ lệnh chỉnh sửa tiếp theo nào).

**Thẩm quyền của hiến chương**: Hiến chương dự án (`.specify/memory/constitution.md`) là **không thể thương lượng** trong phạm vi phân tích này. Mâu thuẫn với hiến chương tự động được xếp mức NGHIÊM TRỌNG và cần điều chỉnh spec, plan hoặc tasks — không được làm suy yếu, diễn giải lại hay âm thầm bỏ qua nguyên tắc. Nếu cần thay đổi chính một nguyên tắc, việc đó phải được thực hiện riêng bằng một lần cập nhật hiến chương rõ ràng bên ngoài `/speckit-analyze`.

## Các bước thực thi

### 1. Khởi tạo ngữ cảnh phân tích

Chạy `.specify/scripts/powershell/check-prerequisites.ps1 -Json -RequireSpec -RequireTasks -IncludeTasks` một lần từ thư mục gốc repo và phân tích JSON để lấy FEATURE_DIR và AVAILABLE_DOCS. Tạo các đường dẫn tuyệt đối:

- SPEC = FEATURE_DIR/spec.md
- PLAN = FEATURE_DIR/plan.md
- TASKS = FEATURE_DIR/tasks.md
- DATA_MODEL = FEATURE_DIR/data-model.md (optional)

Nếu thiếu bất kỳ tệp bắt buộc nào, hãy dừng và báo lỗi (hướng dẫn người dùng chạy lệnh tiên quyết còn thiếu).
Với dấu nháy đơn trong đối số, chẳng hạn "I'm Groot", hãy dùng cú pháp escape: ví dụ 'I'\''m Groot' (hoặc dùng dấu nháy kép nếu có thể: "I'm Groot").

### 2. Tải tài liệu (tiết lộ thông tin từng bước)

Chỉ tải ngữ cảnh tối thiểu cần thiết từ mỗi tài liệu:

**Từ spec.md:**

- Tổng quan/Ngữ cảnh.
- Yêu cầu chức năng.
- Tiêu chí thành công (kết quả có thể đo lường — ví dụ: hiệu năng, bảo mật, tính sẵn sàng, mức độ thành công của người dùng, tác động kinh doanh).
- Câu chuyện người dùng.
- Trường hợp biên (nếu có).

**Từ plan.md:**

- Lựa chọn kiến trúc/ngăn xếp công nghệ.
- Tham chiếu Mô hình dữ liệu.
- Các giai đoạn.
- Ràng buộc kỹ thuật.

**Từ tasks.md:**

- ID tác vụ.
- Mô tả.
- Nhóm giai đoạn.
- Dấu đánh dấu chạy song song [P].
- Đường dẫn tệp được tham chiếu.

**Từ data-model.md (nếu có):**

- Thực thể và tên trường chính xác, vị trí nguồn chuẩn tắc và các ràng buộc được nêu rõ (độ dài tối đa/tối thiểu, nullable/bắt buộc, giá trị enum, quy tắc xác thực), bao gồm cả ràng buộc được mã hóa trong kiểu trường.
- Nếu không có tệp hoặc không có trường bị ràng buộc, việc kiểm tra trường bị ràng buộc không áp dụng; không bịa ra trường hay ràng buộc, cũng không được xem việc thiếu tài liệu tùy chọn này là lý do khiến phân tích thất bại.

**Từ hiến chương:**

- Tải `.specify/memory/constitution.md` để xác thực các nguyên tắc.

### 3. Xây dựng mô hình ngữ nghĩa

Tạo biểu diễn nội bộ (không đưa nguyên văn tài liệu vào kết quả):

- **Danh mục yêu cầu**: Với mỗi Yêu cầu chức năng (FR-###) và Tiêu chí thành công (SC-###), ghi lại một khóa ổn định. Nếu có, dùng mã FR-/SC- được nêu rõ làm khóa chính; tùy chọn tạo thêm slug dạng cụm từ mệnh lệnh để dễ đọc (ví dụ: "Người dùng có thể tải tệp lên" → `user-can-upload-file`). Chỉ đưa vào các mục Tiêu chí thành công đòi hỏi công việc có thể xây dựng (ví dụ: hạ tầng kiểm thử tải, công cụ kiểm toán bảo mật), đồng thời loại trừ các chỉ số kết quả sau phát hành và KPI kinh doanh (ví dụ: "Giảm 50% số phiếu yêu cầu hỗ trợ").
- **Danh mục hành động/câu chuyện người dùng**: Các hành động riêng biệt của người dùng cùng tiêu chí chấp nhận.
- **Ánh xạ phạm vi bao phủ tác vụ**: Ánh xạ mỗi tác vụ vào một hoặc nhiều yêu cầu hoặc câu chuyện (suy luận dựa trên từ khóa/các mẫu tham chiếu rõ ràng như ID hoặc cụm từ khóa).
- **Danh mục trường bị ràng buộc** (nếu áp dụng): Ghi lại từng `Entity.field` chuẩn tắc, các ràng buộc và vị trí của trường trong data-model.md; phân biệt các trường trùng tên thuộc những thực thể khác nhau.
- **Ánh xạ trích dẫn trường** (nếu áp dụng): Ánh xạ các tham chiếu rõ ràng đến data-model.md với định danh `Entity.field` chính xác vào ID tác vụ triển khai và vị trí của tác vụ; giữ lại các tham chiếu chưa phân giải và các ràng buộc được nêu trong tác vụ để dùng trong các lượt phát hiện vấn đề.
- **Tập hợp quy tắc hiến chương**: Trích xuất tên nguyên tắc và các phát biểu chuẩn tắc MUST/SHOULD.

### 4. Các lượt phát hiện vấn đề (phân tích tiết kiệm token)

Tập trung vào các phát hiện có tín hiệu rõ ràng. Giới hạn tổng cộng 50 phát hiện; gộp phần còn lại vào bản tóm tắt các phát hiện vượt giới hạn.

#### A. Phát hiện trùng lặp

- Xác định các yêu cầu gần trùng lặp.
- Đánh dấu cách diễn đạt kém rõ ràng hơn để hợp nhất.

#### B. Phát hiện điểm mơ hồ

- Đánh dấu các tính từ mơ hồ (nhanh, có khả năng mở rộng, an toàn, trực quan, mạnh mẽ) không có tiêu chí đo lường.
- Đánh dấu các chỗ giữ chỗ chưa được giải quyết (TODO, TKTK, ???, `<placeholder>`, v.v.).

#### C. Phát hiện đặc tả chưa đầy đủ

- Yêu cầu có động từ nhưng thiếu đối tượng hoặc kết quả đo lường được.
- Câu chuyện người dùng chưa được đối chiếu với tiêu chí chấp nhận.
- Tác vụ tham chiếu tệp hoặc thành phần chưa được xác định trong spec/plan.

#### D. Đối chiếu với hiến chương

- Bất kỳ yêu cầu hoặc nội dung nào trong plan mâu thuẫn với nguyên tắc MUST.
- Thiếu các phần hoặc cổng chất lượng được hiến chương yêu cầu.

#### E. Khoảng trống về phạm vi bao phủ

- Yêu cầu không có tác vụ nào liên quan.
- Tác vụ không ánh xạ được vào yêu cầu/câu chuyện nào.
- Tiêu chí thành công đòi hỏi công việc có thể xây dựng (hiệu năng, bảo mật, tính sẵn sàng) nhưng không được phản ánh trong tasks.
- Mỗi trường bị ràng buộc chưa được trích dẫn rõ bằng `data-model.md` + `Entity.field` trong ít nhất một tác vụ triển khai. Tham chiếu chung đến tài liệu/thực thể, tên trường đứng riêng và tham chiếu chỉ dùng cho kiểm thử đều không được tính; một tác vụ triển khai dùng chung có thể trích dẫn nhiều trường, bao gồm cả những trường được triển khai trước các câu chuyện sau này.
- Yêu cầu phải có liên kết rõ ràng giữa từng trường được trích dẫn và định nghĩa chuẩn tắc của trường đó. Chỉ việc một tham chiếu tài liệu và tên trường cùng xuất hiện không được xem là trích dẫn; ví dụ, nội dung tác vụ đặt `Request.SuspendReason` thành 500 không được coi là trích dẫn trường chỉ vì tác vụ viện dẫn data-model.md cho `Request.Remark`.
- Báo cáo các trích dẫn trường chưa phân giải kèm ID tác vụ và vị trí của chúng; không được đoán chúng là bí danh hoặc tính chúng là phạm vi bao phủ của trường khác. Đồng thời báo cáo mọi trường chuẩn tắc chưa được bao phủ.

#### F. Không nhất quán

- Trôi lệch thuật ngữ (cùng một khái niệm được gọi bằng tên khác nhau giữa các tệp).
- Thực thể dữ liệu được nhắc đến trong plan nhưng không có trong spec (hoặc ngược lại).
- Mâu thuẫn về thứ tự tác vụ (ví dụ: tác vụ tích hợp xuất hiện trước các tác vụ thiết lập nền tảng mà không có ghi chú về phần phụ thuộc).
- Yêu cầu xung đột (ví dụ: một tài liệu yêu cầu Next.js nhưng tài liệu khác chỉ định Vue).
- Các ràng buộc trường được nêu trong tác vụ mâu thuẫn với data-model.md, kể cả khi có trích dẫn hợp lệ. Hãy đối chiếu nội dung tác vụ của mọi trường được xác định rõ, ngay cả khi thiếu trích dẫn; kiểm tra độ dài, trạng thái nullable/bắt buộc, giá trị enum và quy tắc xác thực.
- Với mỗi điểm không khớp về trường, hãy nêu chính xác `Entity.field`, ID tác vụ, các ràng buộc chuẩn tắc và ràng buộc trong tác vụ, cùng vị trí của cả hai nguồn. Không đánh dấu các tác vụ chỉ có trích dẫn hoặc các cách diễn đạt lại tương đương về ngữ nghĩa là thiếu giá trị ràng buộc. Không tự đặt ra giá trị chuẩn tắc khi ràng buộc trong nguồn không rõ; hãy dùng các lượt phát hiện điểm mơ hồ/đặc tả chưa đầy đủ hiện có để báo định nghĩa chưa rõ.

### 5. Xếp mức độ nghiêm trọng

Dùng tiêu chí gợi ý sau để ưu tiên các phát hiện:

- **NGHIÊM TRỌNG**: Vi phạm nguyên tắc MUST trong hiến chương, thiếu tài liệu đặc tả cốt lõi, hoặc yêu cầu không có phạm vi bao phủ nào khiến chức năng cơ bản bị cản trở.
- **CAO**: Yêu cầu trùng lặp hoặc xung đột, thuộc tính bảo mật/hiệu năng mơ hồ, tiêu chí chấp nhận không thể kiểm thử, thiếu/chưa phân giải trích dẫn trường bị ràng buộc (Phạm vi bao phủ), hoặc ràng buộc tác vụ mâu thuẫn (Không nhất quán); vẫn giữ mức NGHIÊM TRỌNG nếu tiêu chí phía trên áp dụng.
- **TRUNG BÌNH**: Trôi lệch thuật ngữ, thiếu phạm vi bao phủ tác vụ phi chức năng, trường hợp biên được đặc tả chưa đầy đủ.
- **THẤP**: Cải thiện văn phong/cách diễn đạt, dư thừa nhỏ không ảnh hưởng đến thứ tự thực hiện.

### 6. Tạo báo cáo phân tích ngắn gọn

Xuất báo cáo Markdown (không ghi tệp) theo cấu trúc sau:

## Báo cáo phân tích đặc tả

| ID | Danh mục | Mức độ nghiêm trọng | Vị trí | Tóm tắt | Khuyến nghị |
|----|----------|----------|-------------|---------|----------------|
| A1 | Trùng lặp | CAO | spec.md:L120-134 | Hai yêu cầu tương tự nhau ... | Hợp nhất cách diễn đạt; giữ lại phiên bản rõ ràng hơn |

(Thêm một hàng cho mỗi phát hiện; tạo ID ổn định có tiền tố là chữ cái đầu của danh mục.)

**Bảng tóm tắt phạm vi bao phủ:**

| Khóa yêu cầu | Có tác vụ? | ID tác vụ | Ghi chú |
|-----------------|-----------|----------|-------|

**Phạm vi bao phủ trường bị ràng buộc (nếu áp dụng):**

| Trường (`Entity.field`) | Vị trí chuẩn tắc | ID tác vụ triển khai | Ghi chú về phạm vi bao phủ/tính nhất quán |
|------------------------|--------------------|-----------------------|------------------------------|

Dùng bảng phát hiện hiện có cho các vấn đề về trường, bao gồm vị trí nguồn và khuyến nghị có thể thực hiện. Phát hiện về trường cũng tính vào giới hạn 50 phát hiện và phần tóm tắt vượt giới hạn; không thay đổi mẫu số phạm vi bao phủ yêu cầu hiện có hoặc ý nghĩa của bảng phạm vi bao phủ FR/SC.

**Vấn đề đối chiếu với hiến chương:** (nếu có)

**Tác vụ chưa ánh xạ:** (nếu có)

**Chỉ số:**

- Tổng số yêu cầu.
- Tổng số tác vụ.
- Tỷ lệ bao phủ % (yêu cầu có ít nhất 1 tác vụ).
- Số điểm mơ hồ.
- Số nội dung trùng lặp.
- Số vấn đề nghiêm trọng.

### 7. Đưa ra bước tiếp theo

Cuối báo cáo, xuất một khối Bước tiếp theo ngắn gọn:

- Nếu có vấn đề NGHIÊM TRỌNG: Khuyến nghị giải quyết trước khi chạy `/speckit-implement`.
- Nếu chỉ có vấn đề THẤP/TRUNG BÌNH: Người dùng có thể tiếp tục, nhưng hãy đưa ra đề xuất cải thiện.
- Đưa ra gợi ý lệnh cụ thể: ví dụ, "Chạy /speckit-specify để tinh chỉnh", "Chạy /speckit-plan để điều chỉnh kiến trúc", "Chỉnh sửa tasks.md thủ công để bổ sung phạm vi bao phủ cho 'performance-metrics'".

### 8. Đề xuất khắc phục

Hỏi người dùng: "Bạn có muốn tôi đề xuất các chỉnh sửa khắc phục cụ thể cho N vấn đề hàng đầu không?" (KHÔNG tự động áp dụng các chỉnh sửa.)

### 9. Kiểm tra hook mở rộng

Sau khi báo cáo, kiểm tra xem `.specify/extensions.yml` có tồn tại ở thư mục gốc của dự án hay không.
- Nếu có, đọc tệp và tìm các mục trong khóa `hooks.after_analyze`.
- Nếu không thể phân tích cú pháp YAML hoặc YAML không hợp lệ, không được âm thầm bỏ qua: hãy cho người dùng biết không thể đọc `.specify/extensions.yml` (bao gồm lỗi phân tích cú pháp) và chưa kiểm tra hook nào, kể cả các hook bắt buộc (`optional: false`) được đăng ký tại đó; sau đó tiếp tục như bình thường.
- Loại bỏ các hook có `enabled` được đặt rõ ràng thành `false`. Mặc định xem hook không có trường `enabled` là được bật.
- Với mỗi hook còn lại, **không** diễn giải hoặc đánh giá biểu thức `condition` của hook:
  - Nếu hook không có trường `condition`, hoặc trường này là null/rỗng, xem hook là có thể thực thi.
  - Nếu hook định nghĩa `condition` không rỗng, bỏ qua hook và để phần triển khai HookExecutor đánh giá điều kiện.
- Khi tạo lệnh gọi từ tên lệnh của hook, thay dấu chấm (`.`) bằng dấu gạch nối (`-`). Ví dụ: `speckit.git.commit` → `/speckit-git-commit`.
- Với mỗi hook có thể thực thi, xuất nội dung sau dựa trên cờ `optional`:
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
    Sau khi xuất khối trên, bạn PHẢI thực sự gọi hook và chờ hook hoàn tất rồi mới tiếp tục. Hãy chạy theo cách bạn sẽ tự chạy lệnh đó trong agent/phiên này (cách gọi có thể khác mã `{command}` nguyên văn ở trên, ví dụ agent ở chế độ skills chạy lệnh dưới dạng `/skill:speckit-...` hoặc `$speckit-...`). Chỉ xuất khối trên không có nghĩa là hook đã được chạy.
- Nếu không có hook nào được đăng ký hoặc `.specify/extensions.yml` không tồn tại, hãy âm thầm bỏ qua.

## Nguyên tắc vận hành

### Sử dụng ngữ cảnh hiệu quả

- **Tối thiểu hóa token, tập trung vào tín hiệu rõ ràng**: Tập trung vào các phát hiện có thể hành động, không lập tài liệu toàn diện.
- **Tiết lộ thông tin từng bước**: Tải tài liệu theo từng phần; không đổ toàn bộ nội dung vào phân tích.
- **Kết quả tiết kiệm token**: Giới hạn bảng phát hiện ở 50 hàng; tóm tắt phần vượt giới hạn.
- **Kết quả xác định**: Chạy lại khi không có thay đổi phải tạo ra ID và số lượng nhất quán.

### Hướng dẫn phân tích

- **KHÔNG BAO GIỜ sửa đổi tệp** (đây là phân tích chỉ đọc).
- **KHÔNG BAO GIỜ bịa ra các phần bị thiếu** (nếu không có, hãy báo cáo chính xác).
- **Ưu tiên các vi phạm hiến chương** (luôn xếp mức NGHIÊM TRỌNG).
- **Ưu tiên ví dụ cụ thể hơn các quy tắc bao quát** (trích dẫn trường hợp cụ thể, không nêu mẫu chung chung).
- **Báo cáo gọn gàng khi không có vấn đề** (xuất báo cáo thành công kèm thống kê phạm vi bao phủ).

## Ngữ cảnh

$ARGUMENTS
