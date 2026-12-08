---
name: "speckit-implement"
description: "Thực hiện kế hoạch triển khai bằng cách xử lý và thực thi tất cả tác vụ được liệt kê trong tasks.md."
compatibility: "Yêu cầu cấu trúc dự án spec-kit có thư mục .specify/."
metadata:
  author: "github-spec-kit"
  source: "templates/commands/implement.md"
  version: "1.4.8"
---


## Đầu vào của người dùng

```text
$ARGUMENTS
```

Bạn **PHẢI** xem xét đầu vào của người dùng trước khi tiếp tục (nếu đầu vào không rỗng).

## Kiểm tra trước khi thực thi

**Kiểm tra các hook mở rộng (trước khi triển khai)**:
- Kiểm tra xem `.specify/extensions.yml` có tồn tại ở thư mục gốc của dự án hay không.
- Nếu có, hãy đọc tệp đó và tìm các mục trong khóa `hooks.before_implement`.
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

1. Chạy `.specify/scripts/powershell/check-prerequisites.ps1 -Json -RequireTasks -IncludeTasks` từ
   thư mục gốc của repository và phân tích danh sách FEATURE_DIR cùng AVAILABLE_DOCS. Mọi đường dẫn
   phải là đường dẫn tuyệt đối. Với dấu nháy đơn trong đối số, chẳng hạn "I'm Groot", hãy dùng cú
   pháp escape, ví dụ: 'I'\''m Groot' (hoặc dùng dấu nháy kép nếu có thể: "I'm Groot").

2. **Kiểm tra trạng thái các checklist** (nếu FEATURE_DIR/checklists/ tồn tại):
   - Xem các dấu đánh dấu trong checklist là cổng kiểm tra chỉ đọc: quét trạng thái ô, báo cáo trạng
     thái và hỏi trước khi tiếp tục khi cần; KHÔNG sửa đổi các tệp checklist hoặc dấu đánh dấu.
   - `checklists/requirements.md` là checklist tích hợp để đánh giá chất lượng đặc tả, được duy trì
     bởi `/speckit-specify` và `/speckit-clarify`; các checklist tùy chỉnh do `/speckit-checklist`
     tạo ra là hiện vật rà soát chất lượng yêu cầu do người rà soát quản lý.
   - Với checklist tùy chỉnh, `[x]` nghĩa là người rà soát xác định tiêu chí chất lượng yêu cầu đã
     đạt; điều đó KHÔNG có nghĩa là công việc triển khai đã hoàn tất.
   - Quét tất cả tệp checklist trong thư mục checklists/.
   - Với mỗi checklist, đếm:
     - Tổng số mục: mọi dòng khớp với `- [ ]`, `- [X]` hoặc `- [x]`
     - Mục đã đánh dấu: các dòng khớp với `- [X]` hoặc `- [x]`
     - Mục chưa đánh dấu: các dòng khớp với `- [ ]`
   - Tạo bảng trạng thái:

     ```text
     | Checklist | Tổng số | Đã đánh dấu | Chưa đánh dấu | Trạng thái |
     |-----------|-------|---------|-----------|--------|
     | ux.md     | 12    | 12      | 0         | ✓ PASS |
     | test.md   | 8     | 5       | 3         | ✗ FAIL |
     | security.md | 6   | 6       | 0         | ✓ PASS |
     ```

   - Tính trạng thái tổng thể:
     - **PASS**: Tất cả checklist đều không có mục nào chưa đánh dấu
     - **FAIL**: Có ít nhất một checklist còn mục chưa đánh dấu

   - **Nếu có checklist còn mục chưa đánh dấu**:
     - Hiển thị bảng kèm số lượng mục chưa đánh dấu.
     - **DỪNG** và hỏi: "Một số checklist còn mục chưa được đánh dấu. Bạn vẫn muốn tiếp tục triển khai chứ? (yes/no)"
     - Chờ người dùng trả lời trước khi tiếp tục.
     - Nếu người dùng trả lời "no", "wait" hoặc "stop", hãy dừng thực thi.
     - Nếu người dùng trả lời "yes", "proceed" hoặc "continue", hãy tiếp tục sang bước 3.

   - **Nếu tất cả checklist đều đã được đánh dấu**:
     - Hiển thị bảng thể hiện tất cả checklist đều đạt.
     - Tự động tiếp tục sang bước 3.

3. Tải và phân tích ngữ cảnh triển khai:
   - **BẮT BUỘC**: Đọc tasks.md để nắm toàn bộ danh sách tác vụ và kế hoạch thực thi.
   - **BẮT BUỘC**: Đọc plan.md để nắm ngăn xếp công nghệ, kiến trúc và cấu trúc tệp.
   - **NẾU TỒN TẠI**: Đọc data-model.md để nắm các thực thể và mối quan hệ.
   - **NẾU TỒN TẠI**: Đọc contracts/ để nắm đặc tả API và yêu cầu kiểm thử.
   - **NẾU TỒN TẠI**: Đọc research.md để nắm các quyết định và ràng buộc kỹ thuật.
   - **NẾU TỒN TẠI**: Đọc .specify/memory/constitution.md để nắm các ràng buộc quản trị.
   - **NẾU TỒN TẠI**: Đọc quickstart.md để nắm các kịch bản tích hợp.

4. **Xác minh thiết lập dự án**:
   - **BẮT BUỘC**: Tạo hoặc xác minh các tệp ignore dựa trên thiết lập thực tế của dự án:

   **Logic phát hiện và tạo tệp**:
   - Kiểm tra lệnh sau có chạy thành công hay không để xác định repository có phải là git repo không
     (nếu đúng, hãy tạo/xác minh .gitignore):

     ```sh
     git rev-parse --git-dir 2>/dev/null
     ```

   - Kiểm tra có Dockerfile* hoặc Docker trong plan.md hay không → tạo/xác minh .dockerignore.
   - Kiểm tra có .eslintrc* hay không → tạo/xác minh .eslintignore.
   - Kiểm tra có eslint.config.* hay không → đảm bảo các mục `ignores` trong cấu hình bao gồm các
     mẫu cần thiết.
   - Kiểm tra có .prettierrc* hay không → tạo/xác minh .prettierignore.
   - Kiểm tra có .npmrc hoặc package.json hay không → tạo/xác minh .npmignore (nếu phát hành gói).
   - Kiểm tra có tệp Terraform (*.tf) hay không → tạo/xác minh .terraformignore.
   - Kiểm tra có cần .helmignore không (khi có biểu đồ Helm) → tạo/xác minh .helmignore.

   **Nếu tệp ignore đã tồn tại**: Xác minh tệp có các mẫu thiết yếu; chỉ thêm những mẫu quan trọng
   còn thiếu.
   **Nếu chưa có tệp ignore**: Tạo tệp với đầy đủ tập mẫu cho công nghệ đã phát hiện.

   **Các mẫu phổ biến theo công nghệ** (dựa trên ngăn xếp công nghệ trong plan.md):
   - **Node.js/JavaScript/TypeScript**: `node_modules/`, `dist/`, `build/`, `*.log`, `.env*`
   - **Python**: `__pycache__/`, `*.pyc`, `.venv/`, `venv/`, `dist/`, `*.egg-info/`
   - **Java**: `target/`, `*.class`, `*.jar`, `.gradle/`, `build/`
   - **C#/.NET**: `bin/`, `obj/`, `*.user`, `*.suo`, `packages/`
   - **Go**: `*.exe`, `*.test`, `vendor/`, `*.out`
   - **Ruby**: `.bundle/`, `log/`, `tmp/`, `*.gem`, `vendor/bundle/`
   - **PHP**: `vendor/`, `*.log`, `*.cache`, `*.env`
   - **Rust**: `target/`, `debug/`, `release/`, `*.rs.bk`, `*.rlib`, `*.prof*`, `.idea/`, `*.log`, `.env*`
   - **Kotlin**: `build/`, `out/`, `.gradle/`, `.idea/`, `*.class`, `*.jar`, `*.iml`, `*.log`, `.env*`
   - **C++**: `build/`, `bin/`, `obj/`, `out/`, `*.o`, `*.so`, `*.a`, `*.exe`, `*.dll`, `.idea/`, `*.log`, `.env*`
   - **C**: `build/`, `bin/`, `obj/`, `out/`, `*.o`, `*.a`, `*.so`, `*.exe`, `*.dll`, `autom4te.cache/`, `config.status`, `config.log`, `.idea/`, `*.log`, `.env*`
   - **Swift**: `.build/`, `DerivedData/`, `*.swiftpm/`, `Packages/`
   - **R**: `.Rproj.user/`, `.Rhistory`, `.RData`, `.Ruserdata`, `*.Rproj`, `packrat/`, `renv/`
   - **Universal**: `.DS_Store`, `Thumbs.db`, `*.tmp`, `*.swp`, `.vscode/`, `.idea/`

   **Các mẫu riêng cho từng công cụ**:
   - **Docker**: `node_modules/`, `.git/`, `Dockerfile*`, `.dockerignore`, `*.log*`, `.env*`, `coverage/`
   - **ESLint**: `node_modules/`, `dist/`, `build/`, `coverage/`, `*.min.js`
   - **Prettier**: `node_modules/`, `dist/`, `build/`, `coverage/`, `package-lock.json`, `yarn.lock`, `pnpm-lock.yaml`
   - **Terraform**: `.terraform/`, `*.tfstate*`, `*.tfvars`, `.terraform.lock.hcl`
   - **Kubernetes/k8s**: `*.secret.yaml`, `secrets/`, `.kube/`, `kubeconfig*`, `*.key`, `*.crt`

5. Phân tích cấu trúc tasks.md và trích xuất:
   - **Các giai đoạn tác vụ**: Thiết lập, Kiểm thử, Cốt lõi, Tích hợp, Hoàn thiện.
   - **Quan hệ phụ thuộc giữa các tác vụ**: Quy tắc thực thi tuần tự so với song song.
   - **Chi tiết tác vụ**: ID, mô tả, đường dẫn tệp, dấu đánh dấu tác vụ song song [P].
   - **Luồng thực thi**: Thứ tự và yêu cầu phụ thuộc.

6. Thực hiện triển khai theo kế hoạch tác vụ:
   - **Thực thi lần lượt theo giai đoạn**: Hoàn tất từng giai đoạn trước khi chuyển sang giai đoạn kế tiếp.
   - **Tôn trọng các quan hệ phụ thuộc**: Chạy các tác vụ tuần tự theo đúng thứ tự; có thể chạy
     đồng thời các tác vụ song song [P].
   - **Tuân theo phương pháp TDD**: Thực hiện các tác vụ kiểm thử trước các tác vụ triển khai tương ứng.
   - **Điều phối theo tệp**: Các tác vụ tác động đến cùng một tệp phải được chạy tuần tự.
   - **Các điểm kiểm tra xác thực**: Xác minh từng giai đoạn đã hoàn tất trước khi tiếp tục.

7. Quy tắc thực thi triển khai:
   - **Thiết lập trước tiên**: Khởi tạo cấu trúc dự án, các phụ thuộc và cấu hình.
   - **Kiểm thử trước khi viết mã**: Nếu cần, hãy viết kiểm thử cho các hợp đồng, thực thể và kịch
     bản tích hợp.
   - **Phát triển phần cốt lõi**: Triển khai mô hình, dịch vụ, lệnh CLI và endpoint.
   - **Công việc tích hợp**: Kết nối cơ sở dữ liệu, middleware, ghi nhật ký và dịch vụ bên ngoài.
   - **Hoàn thiện và xác thực**: Kiểm thử đơn vị, tối ưu hiệu năng và tài liệu.

8. Theo dõi tiến độ và xử lý lỗi:
   - Báo cáo tiến độ sau mỗi tác vụ hoàn thành.
   - Dừng thực thi nếu bất kỳ tác vụ không chạy song song nào thất bại.
   - Với các tác vụ song song [P], tiếp tục các tác vụ thành công và báo cáo những tác vụ thất bại.
   - Cung cấp thông báo lỗi rõ ràng, kèm ngữ cảnh để gỡ lỗi.
   - Đề xuất các bước tiếp theo nếu không thể tiếp tục triển khai.
   - **QUAN TRỌNG**: Với các tác vụ đã hoàn thành, hãy bảo đảm đánh dấu tác vụ đó là [X] trong tệp tasks.

9. Xác thực việc hoàn tất:
   - Xác minh tất cả tác vụ bắt buộc đã hoàn thành.
   - Kiểm tra các tính năng được triển khai có khớp với đặc tả ban đầu hay không.
   - Xác thực các bài kiểm thử đều đạt và độ bao phủ đáp ứng yêu cầu.
   - Xác nhận việc triển khai tuân theo kế hoạch kỹ thuật.

Lưu ý: Lệnh này giả định tasks.md đã có danh sách tác vụ đầy đủ. Nếu danh sách tác vụ chưa hoàn
chỉnh hoặc bị thiếu, hãy đề xuất chạy `/speckit-tasks` trước để tạo lại danh sách.

## Hook bắt buộc sau khi thực thi

**Bạn PHẢI hoàn tất phần này trước khi báo cáo hoàn thành cho người dùng.**

Kiểm tra xem `.specify/extensions.yml` có tồn tại ở thư mục gốc của dự án hay không.
- Nếu tệp không tồn tại hoặc không có hook nào được đăng ký dưới `hooks.after_implement`, hãy bỏ qua
đến phần Báo cáo hoàn tất.
- Nếu tệp tồn tại, hãy đọc và tìm các mục trong khóa `hooks.after_implement`.
- Nếu không thể phân tích cú pháp YAML hoặc tệp không hợp lệ, đừng âm thầm bỏ qua: hãy cho người dùng
  biết không thể đọc `.specify/extensions.yml` (bao gồm lỗi phân tích cú pháp) và không hook nào
  được kiểm tra, kể cả các hook bắt buộc (`optional: false`) được đăng ký tại đó; sau đó tiếp tục
  đến phần Báo cáo hoàn tất.
- Loại bỏ các hook có `enabled` được đặt rõ ràng thành `false`. Mặc định xem hook không có trường
  `enabled` là được bật.
- Với mỗi hook còn lại, **không** cố diễn giải hoặc đánh giá biểu thức `condition` của hook:
  - Nếu hook không có trường `condition`, hoặc trường này là null/rỗng, hãy xem hook là có thể thực thi.
  - Nếu hook có `condition` không rỗng, hãy bỏ qua hook đó và để phần triển khai HookExecutor đánh
    giá điều kiện.
- Khi tạo lệnh gọi từ tên lệnh của hook, hãy thay dấu chấm (`.`) bằng dấu gạch nối (`-`). Ví dụ,
  `speckit.git.commit` → `/speckit-git-commit`.
- Với mỗi hook có thể thực thi, hãy xuất nội dung sau tùy theo cờ `optional`:
  - **Hook bắt buộc** (`optional: false`) — **Bạn PHẢI xuất `EXECUTE_COMMAND:` cho mỗi hook bắt buộc**:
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
  - **Hook tùy chọn** (`optional: true`):
    ```
    ## Hook mở rộng

    **Hook tùy chọn**: {extension}
    Lệnh: `/{command}`
    Mô tả: {description}

    Lời nhắc: {prompt}
    Để thực thi: `/{command}`
    ```

## Báo cáo hoàn tất

Báo cáo trạng thái cuối cùng cùng bản tóm tắt công việc đã hoàn thành.

## Tiêu chí hoàn tất

- [ ] Tất cả tác vụ trong tasks.md đã hoàn thành và được đánh dấu `[X]`.
- [ ] Việc triển khai đã được xác thực theo đặc tả, kế hoạch và độ bao phủ kiểm thử.
- [ ] Các hook mở rộng đã được gọi hoặc bỏ qua theo đúng quy tắc trong phần Hook bắt buộc sau khi
      thực thi ở trên.
- [ ] Đã báo cáo việc hoàn tất cho người dùng kèm bản tóm tắt công việc đã hoàn thành.
