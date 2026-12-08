---
name: "speckit-converge"
description: "Đối chiếu codebase hiện tại với đặc tả, kế hoạch và danh sách tác vụ của tính năng, sau đó thêm các công việc chưa được thực hiện vào cuối tasks.md để lệnh implement hoàn tất."
compatibility: "Yêu cầu cấu trúc dự án spec-kit có thư mục .specify/."
metadata:
  author: "github-spec-kit"
  source: "templates/commands/converge.md"
  version: "1.4.8"
---


## Đầu vào của người dùng

```text
$ARGUMENTS
```

Bạn **PHẢI** xem xét đầu vào của người dùng trước khi tiếp tục (nếu đầu vào không rỗng).

## Kiểm tra trước khi thực thi

**Kiểm tra các hook mở rộng (trước khi đối chiếu)**:

- Kiểm tra xem `.specify/extensions.yml` có tồn tại ở thư mục gốc của dự án hay không.
- Nếu có, hãy đọc tệp đó và tìm các mục trong khóa `hooks.before_converge`.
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

    ```text
    ## Hook mở rộng

    **Hook trước tùy chọn**: {extension}
    Lệnh: `/{command}`
    Mô tả: {description}

    Lời nhắc: {prompt}
    Để thực thi: `/{command}`
    ```

  - **Hook bắt buộc** (`optional: false`):

    ```text
    ## Hook mở rộng

    **Hook trước tự động**: {extension}
    Đang thực thi: `/{command}`
    EXECUTE_COMMAND: {command}

    Chờ kết quả của lệnh hook trước khi tiếp tục đến phần Mục tiêu.
    ```
    Sau khi xuất khối trên, bạn PHẢI thực sự gọi hook và đợi hook chạy xong rồi mới tiếp tục. Hãy
    chạy hook theo cách bạn sẽ tự chạy lệnh đó trong agent/phiên này (cách gọi có thể khác với mã
    `{command}` hiển thị ở trên, ví dụ agent ở chế độ skills có thể chạy dưới dạng
    `/skill:speckit-...` hoặc `$speckit-...`). Chỉ xuất khối trên không có nghĩa là hook đã được chạy.

- Nếu không có hook nào được đăng ký hoặc `.specify/extensions.yml` không tồn tại, hãy âm thầm bỏ qua.

## Mục tiêu

Thu hẹp khoảng cách giữa những gì đặc tả, kế hoạch và danh sách tác vụ của tính năng yêu cầu với
những gì codebase hiện thực hiện. Đọc `spec.md`, `plan.md` và `tasks.md` như **nguồn ý định duy nhất**
(hiến chương là các ràng buộc chi phối), đánh giá trạng thái mã hiện tại, xác định những yêu cầu,
tiêu chí chấp nhận, quyết định trong kế hoạch và tác vụ hiện có nào chưa được đáp ứng, chưa hoàn tất
hoặc chỉ được đáp ứng một phần, rồi **thêm từng phần việc còn lại thành một tác vụ mới có thể truy
vết** ở cuối `tasks.md` để `/speckit-implement` có thể hoàn tất. Chỉ được chạy lệnh này sau khi
`/speckit-implement` đã chạy trên `tasks.md` hiện tại và `/speckit-tasks` đã tạo ra một `tasks.md`
hoàn chỉnh.

Đây **không phải** công cụ so sánh diff và **không** theo dõi các thay đổi. Lệnh này đánh giá trạng
thái hiện tại của mã dựa trên các hiện vật của tính năng — không dùng git, không so sánh nhánh,
không xem lịch sử.

## Ràng buộc vận hành

**CHỈ ĐƯỢC THÊM VÀO CUỐI, TUYỆT ĐỐI KHÔNG VIẾT LẠI**: Thao tác ghi **duy nhất** của lệnh là thêm
một mục `## Phase N: Convergence` mới vào cuối `tasks.md`. Lệnh TUYỆT ĐỐI KHÔNG ĐƯỢC:

- sửa đổi `spec.md` hoặc `plan.md` dưới bất kỳ hình thức nào;
- viết lại, đánh số lại, sắp xếp lại hoặc xóa bất kỳ tác vụ hiện có nào (kể cả tác vụ thuộc một
  giai đoạn Convergence trước đó);
- sửa đổi, tạo hoặc xóa bất kỳ mã ứng dụng nào — việc hoàn thành các tác vụ được thêm vào là nhiệm
  vụ của `/speckit-implement`.

Khi codebase đã đáp ứng mọi yêu cầu, lệnh PHẢI giữ nguyên `tasks.md` **từng byte một** (không thêm
tiêu đề Convergence rỗng) và báo kết quả không còn việc cần làm.

**Thẩm quyền của hiến chương**: Hiến chương dự án (`.specify/memory/constitution.md`) là
**ràng buộc không thể thương lượng**. Mã vi phạm một nguyên tắc MUST là phát hiện có mức độ
nghiêm trọng cao nhất và phải tạo ra tác vụ khắc phục tương ứng. Nếu hiến chương vẫn là mẫu chưa
được điền, hãy bỏ qua việc kiểm tra hiến chương một cách phù hợp thay vì báo lỗi.

## Các bước thực thi

### 1. Khởi tạo ngữ cảnh đối chiếu

Chạy `.specify/scripts/powershell/check-prerequisites.ps1 -Json -RequireSpec -RequireTasks -IncludeTasks`
một lần từ thư mục gốc của repository và phân tích JSON để lấy FEATURE_DIR và AVAILABLE_DOCS. Xác
định các đường dẫn tuyệt đối:

- SPEC = FEATURE_DIR/spec.md
- PLAN = FEATURE_DIR/plan.md
- TASKS = FEATURE_DIR/tasks.md
- CONSTITUTION = `.specify/memory/constitution.md` (nếu có)
Nếu thiếu `spec.md`, `plan.md` hoặc `tasks.md`, hãy DỪNG và đưa ra thông báo rõ ràng, có thể hành
động, nêu tên lệnh tiên quyết cần chạy (`/speckit-specify` nếu thiếu spec, `/speckit-plan` nếu
thiếu plan, `/speckit-tasks` nếu thiếu tasks). Không tạo kết quả một phần.
Với dấu nháy đơn trong đối số, chẳng hạn "I'm Groot", hãy dùng cú pháp escape, ví dụ:
'I'\''m Groot' (hoặc dùng dấu nháy kép nếu có thể: "I'm Groot").

### 2. Tải các hiện vật (tiết lộ thông tin theo từng bước)

Chỉ tải lượng ngữ cảnh tối thiểu cần thiết từ mỗi hiện vật:

**Từ spec.md:**

- Yêu cầu chức năng (FR-###)
- Tiêu chí thành công (SC-###) — chỉ bao gồm các mục đòi hỏi công việc có thể xây dựng; loại trừ
  chỉ số kết quả sau khi phát hành và KPI kinh doanh.
- Câu chuyện người dùng và các tình huống chấp nhận của chúng
- Các trường hợp biên (nếu có)

**Từ plan.md:**

- Lựa chọn kiến trúc/ngăn xếp công nghệ và các quyết định kỹ thuật
- Tham chiếu đến mô hình dữ liệu
- Các giai đoạn và điểm chạm được nêu tên (tệp/thành phần mà kế hoạch chỉ định sẽ tạo hoặc sửa đổi)
- Các ràng buộc kỹ thuật

**Từ tasks.md:**

- ID của tác vụ (để tính ID tiếp theo và số thứ tự giai đoạn tiếp theo)
- Mô tả, nhóm giai đoạn và đường dẫn tệp được tham chiếu

**Từ constitution (nếu không phải mẫu chưa được điền):**

- Tên nguyên tắc và các tuyên bố quy phạm MUST/SHOULD

### 3. Lập danh mục ý định

Tạo mô hình nội bộ (không lặp lại nguyên văn các hiện vật):

- **Danh mục yêu cầu**: một khóa ổn định cho mỗi FR-### / SC-### / tình huống chấp nhận của câu
  chuyện người dùng (ví dụ `US1/AC2`), cùng với các quyết định trong kế hoạch và nguyên tắc hiến
  chương đặt ra nghĩa vụ có thể xây dựng.
- **Bản đồ phạm vi mã**: từ các đường dẫn tệp được nêu trong `plan.md` và `tasks.md`, cùng với
  việc tìm kiếm từ khóa cho các khái niệm được mô tả trong từng yêu cầu, suy ra tập hợp tệp mã nguồn
  và thành phần nằm trong phạm vi đánh giá. Giới hạn việc đánh giá trong phạm vi này — **không**
  suy diễn phạm vi vượt quá những gì các hiện vật xác định.

### 4. Đánh giá codebase và phân loại phát hiện

Đưa mọi tác vụ hiện có vào danh mục ý định, bất kể trạng thái ô đánh dấu hay giai đoạn Convergence:
việc tuyên bố đã hoàn thành không phải là bằng chứng. Xác minh hành vi hiện tại dựa trên spec, plan,
tasks và constitution; với các chuỗi tác vụ khắc phục, hãy đánh giá hành vi cuối cùng chứ không phải
các chi tiết triển khai đã lỗi thời. Kiểm tra cả nghĩa vụ chưa được đáp ứng lẫn phần triển khai mâu
thuẫn với, vượt quá hoặc nằm ngoài ý định đã nêu.

Với mỗi mục trong danh mục ý định, hãy kiểm tra mã hiện tại thuộc phạm vi và chỉ tạo `Finding` khi
có khoảng trống. Phân loại từng phát hiện theo **loại khoảng trống**:

- **`missing`**: công việc được yêu cầu hoàn toàn chưa có trong mã.
- **`partial`**: công việc đã có nhưng chưa đáp ứng đầy đủ yêu cầu / tiêu chí chấp nhận / quyết định
  trong kế hoạch.
- **`contradicts`**: mã thực hiện điều gì đó xung đột với ý định đã nêu hoặc một nguyên tắc MUST
  trong hiến chương.
- **`unrequested`**: mã có phần việc không được yêu cầu trong spec, plan hoặc tasks (được nêu ra để
  người dùng lưu ý — converge **không** xóa mã, mà chỉ thêm một tác vụ để rà soát/biện minh hoặc xóa
  phần đó).

Mỗi `Finding` ghi lại: ID ổn định, `source-ref` mà phát hiện đó truy nguyên đến, `gap-type`, mức độ
nghiêm trọng và mô tả ngắn gọn, dễ hiểu kèm bằng chứng (tệp/khu vực đã quan sát).

**Trường hợp biên:**

- **Ít hoặc chưa có mã**: xem toàn bộ phạm vi đã chỉ định là công việc còn thiếu (`missing`) thay vì
  xem đây là lỗi.
- **Không còn việc nào**: không tạo phát hiện nào và thực hiện nhánh đã hội tụ ở Bước 7.

### 5. Gán mức độ nghiêm trọng

- **CRITICAL**: vi phạm nguyên tắc MUST trong hiến chương, hoặc có khoảng trống `missing`/
  `contradicts` cản trở chức năng cơ bản của câu chuyện người dùng P1.
- **HIGH**: khoảng trống `missing` hoặc `partial` trong yêu cầu chức năng cốt lõi hay tiêu chí
  chấp nhận.
- **MEDIUM**: khoảng trống `partial` trong yêu cầu phụ, hoặc phần bổ sung `unrequested` chưa rõ lý do.
- **LOW**: khoảng trống `partial` nhỏ, phần hoàn thiện hoặc bổ sung `unrequested` có rủi ro thấp.

### 6. Trình bày tóm tắt phát hiện trong phiên

Trước khi thêm bất kỳ nội dung nào, hãy xuất bản tóm tắt ngắn gọn được phân cấp theo mức độ nghiêm
trọng (chưa ghi vào tệp):

## Các phát hiện khi đối chiếu

| ID | Loại khoảng trống | Mức độ nghiêm trọng | Nguồn | Bằng chứng | Công việc còn lại |
|----|----------|----------|--------|----------|----------------|
| F1 | missing  | HIGH     | FR-008 | Ví dụ: không phát hiện cơ chế chỉ-thêm-vào-cuối trong path/to/module.py khi ghi tasks.md | Thêm cơ chế thực thi chỉ-thêm-vào-cuối |

**Số liệu tóm tắt:**

- Số yêu cầu / tiêu chí chấp nhận đã kiểm tra
- Số quyết định trong kế hoạch đã kiểm tra
- Số nguyên tắc hiến chương đã kiểm tra (hoặc "đã bỏ qua — mẫu")
- Số phát hiện theo loại khoảng trống (missing / partial / contradicts / unrequested)
- Số phát hiện theo mức độ nghiêm trọng

### 7. Thêm tác vụ Convergence (hoặc báo đã hội tụ)

**Nếu có ít nhất một phát hiện cần hành động** (kết quả `tasks_appended`):

Thêm vào **cuối** `tasks.md` theo đúng hợp đồng chỉ-thêm-vào-cuối:

1. Quét mọi ID tác vụ hiện có; đặt `M` là số lớn nhất. Xác định số giai đoạn tiếp theo `N`
   (giai đoạn hiện có cao nhất + 1).
2. Viết một tiêu đề mục mới duy nhất `## Phase N: Convergence`.
3. Với mỗi phát hiện cần hành động, tạo một mục checklist; sắp xếp CRITICAL/HIGH lên trước và gán
   ID có đệm số 0 `T{M+1:03d}, T{M+2:03d}, …`:

   ```markdown
   - [ ] T042 <imperative description> theo <source-ref> (<gap-type>)
   ```

   `<source-ref>` truy nguyên tác vụ đến nguồn gốc của nó, ví dụ: `FR-003`, `SC-002`,
   `US1/AC2`, `plan: quyết định lưu trữ`, `Constitution II`.

   `<gap-type>` là một trong các giá trị `missing`, `partial`, `contradicts`, `unrequested`.

   Các tác vụ khắc phục vi phạm hiến chương PHẢI được xuất trước tiên và ghi mức độ là
   `CRITICAL`.
4. Không bao giờ tái sử dụng hoặc đánh số lại ID hiện có. Nếu đã có giai đoạn Convergence trước đó,
   hãy thêm một giai đoạn mới với số riêng ở phía dưới — không chỉnh sửa giai đoạn cũ.

**Nếu không có phát hiện nào cần hành động** (kết quả `converged`):

- **Không** sửa đổi `tasks.md` dưới bất kỳ hình thức nào — không thêm tiêu đề giai đoạn rỗng.
- Báo cáo: **"✅ Đã hội tụ — phần triển khai đáp ứng đặc tả, kế hoạch và danh sách tác vụ."**
- Bao gồm số lượng tóm tắt những nội dung đã kiểm tra.

### 8. Đưa ra các bước tiếp theo (bàn giao)

- Với kết quả `tasks_appended`: nêu số tác vụ đã thêm và chúng được thêm vào giai đoạn nào; đề xuất
  chạy `/speckit-implement` để hoàn tất chúng; lưu ý rằng lần chạy converge tiếp theo sẽ phát hiện
  ít hoặc không còn mục nào.
- Với kết quả `converged`: đề xuất chuyển sang rà soát / mở PR. Không cần chạy implement thêm lần
  nào cho phạm vi đã được đặc tả của tính năng này.

### 9. Kiểm tra các hook mở rộng

Sau khi tạo kết quả, hãy kiểm tra xem `.specify/extensions.yml` có tồn tại ở thư mục gốc của dự án
hay không.

- Nếu có, hãy đọc tệp đó và tìm các mục trong khóa `hooks.after_converge`.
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
- Báo kết quả đối chiếu (`converged` hoặc `tasks_appended`) trong phiên trước khi liệt kê hook để
  người dùng có thể quyết định có chạy các lệnh tiếp theo tùy chọn hay không.
- Khi tạo lệnh gọi từ tên lệnh của hook, hãy thay dấu chấm (`.`) bằng dấu gạch nối (`-`). Ví dụ,
  `speckit.git.commit` → `/speckit-git-commit`.
- Với mỗi hook có thể thực thi, hãy xuất nội dung sau tùy theo cờ `optional`:
  - **Hook tùy chọn** (`optional: true`):

    ```text
    ## Hook mở rộng

    **Hook tùy chọn**: {extension}
    Lệnh: `/{command}`
    Mô tả: {description}

    Lời nhắc: {prompt}
    Để thực thi: `/{command}`
    ```

  - **Hook bắt buộc** (`optional: false`):

    ```text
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
