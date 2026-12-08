---
name: "speckit-checklist"
description: "Tạo danh sách kiểm tra tùy chỉnh cho tính năng hiện tại dựa trên yêu cầu của người dùng."
compatibility: "Yêu cầu cấu trúc dự án spec-kit có thư mục .specify/"
metadata:
  author: "github-spec-kit"
  source: "templates/commands/checklist.md"
  version: "1.4.8"
---


## Mục đích của danh sách kiểm tra: “Kiểm thử đơn vị cho yêu cầu viết bằng ngôn ngữ tự nhiên”

**KHÁI NIỆM CỐT LÕI**: Danh sách kiểm tra là **KIỂM THỬ ĐƠN VỊ CHO CÁCH VIẾT YÊU CẦU** — chúng xác thực chất lượng, độ rõ ràng và tính đầy đủ của các yêu cầu trong một lĩnh vực nhất định.

**KHÔNG dùng để xác minh/kiểm thử**:

- ❌ KHÔNG phải “Xác minh nút được nhấp đúng cách”
- ❌ KHÔNG phải “Kiểm thử xem xử lý lỗi có hoạt động”
- ❌ KHÔNG phải “Xác nhận API trả về 200”
- ❌ KHÔNG dùng để kiểm tra mã nguồn/cách triển khai có khớp với đặc tả hay không

**DÙNG để xác thực chất lượng yêu cầu**:

- ✅ “Yêu cầu về thứ bậc thị giác đã được xác định cho mọi loại thẻ chưa?” (tính đầy đủ)
- ✅ “‘Hiển thị nổi bật’ đã được định lượng bằng kích thước/vị trí cụ thể chưa?” (độ rõ ràng)
- ✅ “Yêu cầu về trạng thái di chuột có nhất quán trên mọi thành phần tương tác không?” (tính nhất quán)
- ✅ “Yêu cầu về khả năng truy cập cho thao tác bằng bàn phím đã được xác định chưa?” (phạm vi bao phủ)
- ✅ “Đặc tả có quy định điều gì xảy ra khi ảnh logo không tải được không?” (trường hợp biên)

**Ẩn dụ**: Nếu đặc tả là mã nguồn được viết bằng ngôn ngữ tự nhiên, thì danh sách kiểm tra là bộ kiểm thử đơn vị của nó. Bạn đang kiểm tra xem các yêu cầu có được viết tốt, đầy đủ, không mơ hồ và sẵn sàng để triển khai hay không — KHÔNG phải kiểm tra xem phần triển khai có hoạt động hay không.

**Quyền sở hữu và vòng đời của ô đánh dấu**:

- Các danh sách kiểm tra tùy chỉnh do lệnh này tạo ra là tài liệu đánh giá chất lượng yêu cầu thuộc quyền quản lý của người đánh giá.
- `[x]` có nghĩa là người đánh giá xác định tiêu chí chất lượng yêu cầu đã được đáp ứng.
- `[x]` KHÔNG có nghĩa là công việc triển khai đã hoàn tất.
- Lệnh này tạo hoặc nối thêm các mục danh sách kiểm tra; lệnh TUYỆT ĐỐI KHÔNG ĐƯỢC đánh dấu `[x]` cho các mục vừa tạo.
- Agent chỉ có thể hỗ trợ đánh giá các mục khi người đánh giá yêu cầu rõ ràng.
- `checklists/requirements.md` là danh sách kiểm tra chất lượng đặc tả tích hợp riêng, do `/speckit-specify` và `/speckit-clarify` duy trì; không áp dụng ngoại lệ đó cho các danh sách kiểm tra tùy chỉnh được tạo tại đây.

## Đầu vào từ người dùng

```text
$ARGUMENTS
```

Bạn **PHẢI** xem xét nội dung người dùng nhập trước khi tiếp tục (nếu không để trống).

## Kiểm tra trước khi thực thi

**Kiểm tra các hook mở rộng (trước khi tạo danh sách kiểm tra)**:
- Kiểm tra xem `.specify/extensions.yml` có tồn tại ở thư mục gốc của dự án hay không.
- Nếu có, đọc tệp và tìm các mục trong khóa `hooks.before_checklist`.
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

    Chờ kết quả của lệnh hook trước khi tiếp tục đến Các bước thực thi.
    ```
    Sau khi xuất khối trên, bạn PHẢI thực sự gọi hook và chờ hook hoàn tất rồi mới tiếp tục. Hãy chạy theo cách bạn sẽ tự chạy lệnh đó trong agent/phiên này (cách gọi có thể khác mã `{command}` nguyên văn ở trên, ví dụ agent ở chế độ skills chạy lệnh dưới dạng `/skill:speckit-...` hoặc `$speckit-...`). Chỉ xuất khối trên không có nghĩa là hook đã được chạy.
- Nếu không có hook nào được đăng ký hoặc `.specify/extensions.yml` không tồn tại, hãy âm thầm bỏ qua.

## Các bước thực thi

1. **Thiết lập**: Chạy `.specify/scripts/powershell/check-prerequisites.ps1 -Json -Template checklist-template` từ thư mục gốc repo và phân tích JSON để lấy FEATURE_DIR, danh sách AVAILABLE_DOCS và TEMPLATE_CONTENT.
   - Mọi đường dẫn tệp phải là đường dẫn tuyệt đối.
   - Với dấu nháy đơn trong đối số, chẳng hạn "I'm Groot", hãy dùng cú pháp escape: ví dụ 'I'\''m Groot' (hoặc dùng dấu nháy kép nếu có thể: "I'm Groot").

2. **NẾU TỒN TẠI**: Tải `.specify/memory/constitution.md` để đọc các nguyên tắc và ràng buộc quản trị của dự án.

3. **Làm rõ ý định (động)**: Tạo tối đa BA câu hỏi làm rõ ban đầu theo ngữ cảnh (không dùng danh sách câu hỏi soạn sẵn). Các câu hỏi PHẢI:
   - Được tạo dựa trên cách diễn đạt của người dùng và các tín hiệu trích xuất từ spec/plan/tasks.
   - Chỉ hỏi về thông tin làm thay đổi đáng kể nội dung danh sách kiểm tra.
   - Bỏ qua từng câu riêng lẻ nếu `$ARGUMENTS` đã nêu rõ nội dung đó.
   - Ưu tiên độ chính xác hơn phạm vi rộng.

   Thuật toán tạo câu hỏi:
   1. Trích xuất tín hiệu: từ khóa lĩnh vực tính năng (ví dụ: auth, latency, UX, API), dấu hiệu rủi ro ("critical", "must", "compliance"), gợi ý về các bên liên quan ("QA", "review", "security team") và sản phẩm bàn giao được nêu rõ ("a11y", "rollback", "contracts").
   2. Nhóm tín hiệu thành các lĩnh vực trọng tâm tiềm năng (tối đa 4), xếp theo mức độ liên quan.
   3. Nếu chưa được nêu rõ, xác định đối tượng và thời điểm sử dụng có khả năng phù hợp (tác giả, người đánh giá, QA, phát hành).
   4. Phát hiện các khía cạnh còn thiếu: độ rộng phạm vi, độ sâu/mức độ nghiêm ngặt, trọng tâm rủi ro, giới hạn loại trừ, tiêu chí chấp nhận có thể đo lường.
   5. Đặt câu hỏi dựa trên các dạng mẫu sau:
      - Làm rõ phạm vi (ví dụ: "Nội dung này có nên bao gồm các điểm tích hợp với X và Y hay chỉ giới hạn ở tính đúng đắn của mô-đun cục bộ?")
      - Ưu tiên rủi ro (ví dụ: "Trong các lĩnh vực rủi ro tiềm ẩn này, những lĩnh vực nào cần có bước kiểm soát bắt buộc?")
      - Hiệu chỉnh độ sâu (ví dụ: "Đây là danh sách kiểm tra sơ bộ nhẹ trước khi commit hay là cổng kiểm soát chính thức trước khi phát hành?")
      - Xác định đối tượng (ví dụ: "Chỉ tác giả sử dụng danh sách này hay đồng nghiệp cũng dùng khi review PR?")
      - Loại trừ khỏi phạm vi (ví dụ: "Trong lần này, có nên nêu rõ rằng các mục tinh chỉnh hiệu năng nằm ngoài phạm vi không?")
      - Khoảng trống về loại tình huống (ví dụ: "Chưa thấy luồng khôi phục — các đường lui hoặc lỗi một phần có thuộc phạm vi không?")

   Quy tắc định dạng câu hỏi:
   - Nếu đưa ra các lựa chọn, hãy tạo bảng ngắn gọn với các cột: Option | Candidate | Why It Matters.
   - Tối đa các lựa chọn từ A–E; không dùng bảng nếu câu trả lời tự do rõ ràng hơn.
   - Không bao giờ yêu cầu người dùng nhắc lại điều họ đã nói.
   - Tránh suy đoán về các hạng mục (không bịa đặt). Nếu chưa chắc chắn, hãy hỏi rõ: "Xác nhận xem X có thuộc phạm vi không."

   Giá trị mặc định khi không thể tương tác:
   - Độ sâu: Tiêu chuẩn
   - Đối tượng: Người review (PR) nếu liên quan đến mã nguồn; nếu không thì là tác giả
   - Trọng tâm: Hai nhóm liên quan nhất

   Xuất các câu hỏi (gắn nhãn Q1/Q2/Q3). Sau khi nhận câu trả lời: nếu còn ít nhất 2 loại tình huống (Thay thế / Ngoại lệ / Khôi phục / Lĩnh vực phi chức năng) chưa rõ, bạn CÓ THỂ hỏi thêm tối đa HAI câu hỏi tiếp nối có trọng tâm (Q4/Q5), mỗi câu có một dòng giải thích lý do (ví dụ: "Rủi ro về luồng khôi phục chưa được giải quyết"). Tổng số câu hỏi không được vượt quá năm. Không hỏi tiếp nếu người dùng chủ động từ chối.

4. **Hiểu yêu cầu của người dùng**: Kết hợp `$ARGUMENTS` và các câu trả lời làm rõ:
   - Xác định chủ đề danh sách kiểm tra (ví dụ: security, review, deploy, ux).
   - Tổng hợp các mục bắt buộc mà người dùng nêu rõ.
   - Ánh xạ các lựa chọn trọng tâm vào khung danh mục.
   - Suy luận ngữ cảnh còn thiếu từ spec/plan/tasks (KHÔNG bịa đặt).

5. **Tải ngữ cảnh tính năng**: Đọc từ FEATURE_DIR:
   - spec.md: Các yêu cầu và phạm vi của tính năng.
   - plan.md (nếu tồn tại): Chi tiết kỹ thuật và các phần phụ thuộc.
   - tasks.md (nếu tồn tại): Các tác vụ triển khai.

   **Chiến lược tải ngữ cảnh**:
   - Chỉ tải những phần cần thiết liên quan đến các lĩnh vực trọng tâm đang xét (tránh đổ toàn bộ nội dung tệp).
   - Ưu tiên tóm tắt các phần dài thành các gạch đầu dòng ngắn gọn về tình huống/yêu cầu.
   - Áp dụng cách trình bày thông tin từng bước: chỉ truy xuất thêm nếu phát hiện khoảng trống.
   - Nếu tài liệu nguồn lớn, hãy tạo các mục tóm tắt trung gian thay vì nhúng nguyên văn.

6. **Tạo danh sách kiểm tra** — Dùng TEMPLATE_CONTENT làm khuôn cấu trúc và tạo “Kiểm thử đơn vị cho yêu cầu”:
   - Tạo thư mục `FEATURE_DIR/checklists/` nếu chưa tồn tại.
   - Tạo tên tệp danh sách kiểm tra duy nhất:
     - Dùng tên ngắn gọn, mô tả lĩnh vực (ví dụ: `ux.md`, `api.md`, `security.md`).
     - Định dạng: `[domain].md`.
   - Cách xử lý tệp:
     - Nếu tệp CHƯA tồn tại: Tạo tệp mới và đánh số các mục bắt đầu từ CHK001.
     - Nếu tệp đã tồn tại: Nối các mục mới vào tệp hiện có, tiếp tục từ ID CHK cuối cùng (ví dụ: nếu mục cuối là CHK015, bắt đầu các mục mới từ CHK016).
   - Không bao giờ xóa hoặc thay thế nội dung danh sách kiểm tra hiện có — luôn giữ nguyên và nối thêm.
   - Để mọi mục mới tạo ở trạng thái chưa đánh dấu (`[ ]`); trạng thái ô đánh dấu thuộc quyền quyết định của người review.

   **NGUYÊN TẮC CỐT LÕI — Kiểm thử yêu cầu, không kiểm thử cách triển khai**:
   Mỗi mục trong danh sách kiểm tra PHẢI đánh giá CHÍNH CÁC YÊU CẦU về:
   - **Tính đầy đủ**: Đã có tất cả yêu cầu cần thiết chưa?
   - **Độ rõ ràng**: Yêu cầu có cụ thể và không mơ hồ không?
   - **Tính nhất quán**: Các yêu cầu có khớp với nhau không?
   - **Khả năng đo lường**: Có thể xác minh yêu cầu một cách khách quan không?
   - **Phạm vi bao phủ**: Đã đề cập mọi tình huống/trường hợp biên chưa?

   **Cấu trúc danh mục** — Nhóm các mục theo khía cạnh chất lượng yêu cầu:
   - **Tính đầy đủ của yêu cầu** (Mọi yêu cầu cần thiết đã được ghi lại chưa?)
   - **Độ rõ ràng của yêu cầu** (Yêu cầu có cụ thể và không mơ hồ không?)
   - **Tính nhất quán của yêu cầu** (Các yêu cầu có khớp nhau mà không mâu thuẫn không?)
   - **Chất lượng tiêu chí chấp nhận** (Tiêu chí thành công có đo lường được không?)
   - **Phạm vi bao phủ tình huống** (Đã đề cập mọi luồng/trường hợp chưa?)
   - **Phạm vi bao phủ trường hợp biên** (Các điều kiện biên đã được xác định chưa?)
   - **Yêu cầu phi chức năng** (Đã nêu các yêu cầu về hiệu năng, bảo mật, khả năng truy cập, v.v. chưa?)
   - **Phần phụ thuộc và giả định** (Đã ghi lại và xác thực chúng chưa?)
   - **Điểm mơ hồ và mâu thuẫn** (Cần làm rõ điều gì?)

   **CÁCH VIẾT CÁC MỤC TRONG DANH SÁCH KIỂM TRA — “Kiểm thử đơn vị cho yêu cầu viết bằng ngôn ngữ tự nhiên”**:

   ❌ **SAI** (Kiểm thử cách triển khai):
   - "Xác minh trang đích hiển thị 3 thẻ tập"
   - "Kiểm thử trạng thái di chuột trên máy tính"
   - "Xác nhận nhấp vào logo sẽ về trang chủ"

   ✅ **ĐÚNG** (Kiểm thử chất lượng yêu cầu):
   - "Đã quy định chính xác số lượng và bố cục các tập được làm nổi bật chưa?" [Tính đầy đủ]
   - "‘Hiển thị nổi bật’ đã được định lượng bằng kích thước/vị trí cụ thể chưa?" [Độ rõ ràng]
   - "Yêu cầu về trạng thái di chuột có nhất quán trên mọi thành phần tương tác không?" [Tính nhất quán]
   - "Đã xác định yêu cầu điều hướng bằng bàn phím cho mọi thành phần giao diện tương tác chưa?" [Phạm vi bao phủ]
   - "Đã nêu hành vi dự phòng khi ảnh logo không tải được chưa?" [Trường hợp biên]
   - "Đã xác định trạng thái tải cho dữ liệu tập được tải bất đồng bộ chưa?" [Tính đầy đủ]
   - "Đặc tả có xác định thứ bậc thị giác giữa các thành phần giao diện cạnh tranh nhau không?" [Độ rõ ràng]

   **CẤU TRÚC MỤC**:
   Mỗi mục nên tuân theo mẫu sau:
   - Có dạng câu hỏi về chất lượng yêu cầu.
   - Tập trung vào nội dung ĐƯỢC VIẾT (hoặc chưa được viết) trong spec/plan.
   - Nêu khía cạnh chất lượng trong ngoặc vuông [Tính đầy đủ/Độ rõ ràng/Tính nhất quán/v.v.].
   - Tham chiếu phần đặc tả bằng `[Spec §X.Y]` khi kiểm tra các yêu cầu hiện có.
   - Dùng dấu `[Gap]` khi kiểm tra các yêu cầu còn thiếu.

   **VÍ DỤ THEO KHÍA CẠNH CHẤT LƯỢNG**:

   Tính đầy đủ:
   - "Đã xác định yêu cầu xử lý lỗi cho mọi dạng lỗi API chưa? [Khoảng trống]"
   - "Đã nêu yêu cầu về khả năng truy cập cho mọi thành phần tương tác chưa? [Tính đầy đủ]"
   - "Đã xác định các điểm ngắt dành cho thiết bị di động trong bố cục thích ứng chưa? [Khoảng trống]"

   Độ rõ ràng:
   - "‘Tải nhanh’ đã được định lượng bằng các ngưỡng thời gian cụ thể chưa? [Độ rõ ràng, Spec §NFR-2]"
   - "Đã xác định rõ tiêu chí chọn ‘các tập liên quan’ chưa? [Độ rõ ràng, Spec §FR-5]"
   - "‘Nổi bật’ đã được định nghĩa bằng các thuộc tính thị giác có thể đo lường chưa? [Điểm mơ hồ, Spec §FR-4]"

   Tính nhất quán:
   - "Các yêu cầu điều hướng có thống nhất trên mọi trang không? [Tính nhất quán, Spec §FR-10]"
   - "Yêu cầu về thành phần thẻ có nhất quán giữa trang đích và trang chi tiết không? [Tính nhất quán]"

   Phạm vi bao phủ:
   - "Đã xác định yêu cầu cho tình huống không có dữ liệu (không có tập nào) chưa? [Phạm vi bao phủ, Trường hợp biên]"
   - "Đã đề cập các tình huống nhiều người dùng tương tác đồng thời chưa? [Phạm vi bao phủ, Khoảng trống]"
   - "Đã nêu yêu cầu cho trường hợp tải dữ liệu không đầy đủ chưa? [Phạm vi bao phủ, Luồng ngoại lệ]"

   Khả năng đo lường:
   - "Yêu cầu về thứ bậc thị giác có thể đo lường/kiểm thử được không? [Tiêu chí chấp nhận, Spec §FR-1]"
   - "Có thể xác minh khách quan ‘trọng lượng thị giác cân bằng’ không? [Khả năng đo lường, Spec §FR-2]"

   **Phân loại và phạm vi bao phủ tình huống** (Tập trung vào chất lượng yêu cầu):
   - Kiểm tra xem đã có yêu cầu cho các tình huống chính, thay thế, ngoại lệ/lỗi, khôi phục và phi chức năng hay chưa.
   - Với mỗi loại tình huống, hãy hỏi: "Yêu cầu cho [loại tình huống] đã đầy đủ, rõ ràng và nhất quán chưa?"
   - Nếu thiếu một loại tình huống: "Yêu cầu cho [loại tình huống] được chủ ý loại trừ hay đang bị thiếu? [Khoảng trống]"
   - Khi có thay đổi trạng thái, hãy tính đến khả năng phục hồi/hoàn tác: "Đã xác định yêu cầu hoàn tác khi di trú thất bại chưa? [Khoảng trống]"

   **Yêu cầu truy xuất nguồn gốc**:
   - TỐI THIỂU: ≥80% số mục PHẢI có ít nhất một tham chiếu truy xuất nguồn gốc.
   - Mỗi mục nên tham chiếu phần đặc tả `[Spec §X.Y]` hoặc dùng các dấu: `[Gap]`, `[Ambiguity]`, `[Conflict]`, `[Assumption]`.
   - Nếu chưa có hệ thống ID: "Đã thiết lập quy ước ID cho yêu cầu và tiêu chí chấp nhận chưa? [Truy xuất nguồn gốc]"

   **Nêu rõ và xử lý vấn đề** (Vấn đề về chất lượng yêu cầu):
   Đặt câu hỏi về chính các yêu cầu:
   - Điểm mơ hồ: "Thuật ngữ ‘nhanh’ đã được định lượng bằng các chỉ số cụ thể chưa? [Điểm mơ hồ, Spec §NFR-1]"
   - Mâu thuẫn: "Yêu cầu điều hướng trong §FR-10 và §FR-10a có mâu thuẫn không? [Mâu thuẫn]"
   - Giả định: "Giả định ‘API podcast luôn khả dụng’ đã được xác thực chưa? [Giả định]"
   - Phần phụ thuộc: "Đã ghi lại yêu cầu đối với API podcast bên ngoài chưa? [Phần phụ thuộc, Khoảng trống]"
   - Định nghĩa còn thiếu: "‘Thứ bậc thị giác’ đã được định nghĩa bằng các tiêu chí có thể đo lường chưa? [Khoảng trống]"

   **Hợp nhất nội dung**:
   - Giới hạn mềm: Nếu có hơn 40 mục ứng viên ban đầu, hãy ưu tiên theo rủi ro/tác động.
   - Gộp các mục gần trùng lặp cùng kiểm tra một khía cạnh của yêu cầu.
   - Nếu có hơn 5 trường hợp biên ít tác động, hãy gộp thành một mục: "Các trường hợp biên X, Y, Z đã được đề cập trong yêu cầu chưa? [Phạm vi bao phủ]"

   **🚫 TUYỆT ĐỐI CẤM** — Những nội dung này biến danh sách thành kiểm thử triển khai thay vì kiểm thử yêu cầu:
   - ❌ Bất kỳ mục nào bắt đầu bằng "Xác minh", "Kiểm thử", "Xác nhận", "Kiểm tra" rồi mô tả hành vi triển khai.
   - ❌ Tham chiếu đến việc chạy mã, hành động của người dùng hoặc hành vi của hệ thống.
   - ❌ "Hiển thị đúng", "hoạt động tốt", "chức năng như mong đợi".
   - ❌ "Nhấp", "điều hướng", "kết xuất", "tải", "thực thi".
   - ❌ Ca kiểm thử, kế hoạch kiểm thử, quy trình QA.
   - ❌ Chi tiết triển khai (framework, API, thuật toán).

   **✅ MẪU BẮT BUỘC** — Những mẫu này kiểm tra chất lượng yêu cầu:
   - ✅ "Đã xác định/quy định/ghi lại [loại yêu cầu] cho [tình huống] chưa?"
   - ✅ "[Thuật ngữ mơ hồ] đã được định lượng/làm rõ bằng tiêu chí cụ thể chưa?"
   - ✅ "Các yêu cầu trong [phần A] và [phần B] có nhất quán không?"
   - ✅ "Có thể đo lường/xác minh khách quan [yêu cầu] không?"
   - ✅ "Các [trường hợp biên/tình huống] đã được đề cập trong yêu cầu chưa?"
   - ✅ "Đặc tả có quy định [khía cạnh còn thiếu] không?"

7. **Tham chiếu cấu trúc**: Tạo danh sách kiểm tra theo khuôn mẫu chuẩn trong `.specify/templates/checklist-template.md` về tiêu đề, phần siêu dữ liệu, tiêu đề danh mục, ghi chú quyền sở hữu, phần ghi chú và định dạng ID. Nếu không có khuôn mẫu, hãy dùng: tiêu đề H1, các dòng siêu dữ liệu về mục đích/ngày tạo, ghi chú quyền sở hữu giải thích rằng `[x]` có nghĩa là người review chấp thuận chất lượng yêu cầu, các phần danh mục `##` chứa các dòng `- [ ] CHK### <requirement item>` với ID tăng dần trên toàn cục bắt đầu từ CHK001, và ghi chú rằng `/speckit-implement` đọc trạng thái danh sách kiểm tra nhưng không sửa các dấu đánh dấu.

8. **Báo cáo**: Xuất đường dẫn đầy đủ đến tệp danh sách kiểm tra, số lượng mục và tóm tắt việc lần chạy này tạo tệp mới hay nối thêm vào tệp hiện có. Tóm tắt:
   - Các lĩnh vực trọng tâm đã chọn.
   - Mức độ sâu.
   - Đối tượng/thời điểm sử dụng.
   - Mọi mục bắt buộc do người dùng nêu rõ đã được đưa vào.

**Quan trọng**: Mỗi lần gọi lệnh `/speckit-checklist` đều dùng tên tệp danh sách kiểm tra ngắn gọn, có tính mô tả và tạo tệp mới hoặc nối thêm vào tệp hiện có. Nhờ đó:

- Có thể có nhiều danh sách kiểm tra thuộc các loại khác nhau (ví dụ: `ux.md`, `test.md`, `security.md`).
- Tên tệp đơn giản, dễ nhớ và thể hiện mục đích của danh sách kiểm tra.
- Dễ dàng nhận diện và điều hướng trong thư mục `checklists/`.

Để tránh lộn xộn, hãy dùng các loại có tên mô tả rõ ràng và dọn dẹp các danh sách kiểm tra đã lỗi thời khi hoàn tất.

## Ví dụ về loại danh sách kiểm tra và các mục mẫu

**Chất lượng yêu cầu UX:** `ux.md`

Các mục mẫu (kiểm thử yêu cầu, KHÔNG kiểm thử cách triển khai):

- "Yêu cầu về thứ bậc thị giác đã được xác định bằng các tiêu chí có thể đo lường chưa? [Độ rõ ràng, Spec §FR-1]"
- "Số lượng và vị trí các thành phần giao diện đã được nêu rõ chưa? [Tính đầy đủ, Spec §FR-1]"
- "Yêu cầu về trạng thái tương tác (di chuột, focus, kích hoạt) có được xác định nhất quán không? [Tính nhất quán]"
- "Đã nêu yêu cầu về khả năng truy cập cho mọi thành phần tương tác chưa? [Phạm vi bao phủ, Khoảng trống]"
- "Đã xác định hành vi dự phòng khi ảnh không tải được chưa? [Trường hợp biên, Khoảng trống]"
- "Có thể đo lường khách quan ‘hiển thị nổi bật’ không? [Khả năng đo lường, Spec §FR-4]"

**Chất lượng yêu cầu API:** `api.md`

Các mục mẫu:

- "Định dạng phản hồi lỗi đã được nêu cho mọi tình huống thất bại chưa? [Tính đầy đủ]"
- "Yêu cầu giới hạn tốc độ đã được định lượng bằng các ngưỡng cụ thể chưa? [Độ rõ ràng]"
- "Yêu cầu xác thực có nhất quán trên mọi endpoint không? [Tính nhất quán]"
- "Đã xác định yêu cầu thử lại/hết thời gian chờ cho các phần phụ thuộc bên ngoài chưa? [Phạm vi bao phủ, Khoảng trống]"
- "Chiến lược tạo phiên bản đã được ghi lại trong các yêu cầu chưa? [Khoảng trống]"

**Chất lượng yêu cầu hiệu năng:** `performance.md`

Các mục mẫu:

- "Yêu cầu hiệu năng đã được định lượng bằng các chỉ số cụ thể chưa? [Độ rõ ràng]"
- "Đã xác định mục tiêu hiệu năng cho mọi hành trình quan trọng của người dùng chưa? [Phạm vi bao phủ]"
- "Đã nêu yêu cầu hiệu năng trong các điều kiện tải khác nhau chưa? [Tính đầy đủ]"
- "Có thể đo lường khách quan các yêu cầu hiệu năng không? [Khả năng đo lường]"
- "Đã xác định yêu cầu suy giảm dịch vụ cho tình huống tải cao chưa? [Trường hợp biên, Khoảng trống]"

**Chất lượng yêu cầu bảo mật:** `security.md`

Các mục mẫu:

- "Đã nêu yêu cầu xác thực cho mọi tài nguyên được bảo vệ chưa? [Phạm vi bao phủ]"
- "Đã xác định yêu cầu bảo vệ dữ liệu nhạy cảm chưa? [Tính đầy đủ]"
- "Mô hình đe dọa đã được ghi lại và các yêu cầu có khớp với mô hình đó không? [Truy xuất nguồn gốc]"
- "Yêu cầu bảo mật có nhất quán với nghĩa vụ tuân thủ không? [Tính nhất quán]"
- "Đã xác định yêu cầu ứng phó khi có sự cố/lỗ hổng bảo mật chưa? [Khoảng trống, Luồng ngoại lệ]"

## Phản ví dụ: Những việc KHÔNG nên làm

**❌ SAI — Những mục này kiểm thử cách triển khai, không phải yêu cầu:**

```markdown
- [ ] CHK001 - Xác minh trang đích hiển thị 3 thẻ tập [Spec §FR-001]
- [ ] CHK002 - Kiểm thử trạng thái di chuột hoạt động chính xác trên máy tính [Spec §FR-003]
- [ ] CHK003 - Xác nhận nhấp vào logo sẽ điều hướng về trang chủ [Spec §FR-010]
- [ ] CHK004 - Kiểm tra mục tập liên quan hiển thị 3–5 tập [Spec §FR-005]
```

**✅ ĐÚNG — Những mục này kiểm thử chất lượng yêu cầu:**

```markdown
- [ ] CHK001 - Số lượng và bố cục các tập được làm nổi bật đã được nêu rõ chưa? [Tính đầy đủ, Spec §FR-001]
- [ ] CHK002 - Yêu cầu về trạng thái di chuột có được xác định nhất quán cho mọi thành phần tương tác không? [Tính nhất quán, Spec §FR-003]
- [ ] CHK003 - Yêu cầu điều hướng cho mọi thành phần thương hiệu có thể nhấp đã rõ ràng chưa? [Độ rõ ràng, Spec §FR-010]
- [ ] CHK004 - Tiêu chí lựa chọn các tập liên quan đã được ghi lại chưa? [Khoảng trống, Spec §FR-005]
- [ ] CHK005 - Đã xác định yêu cầu về trạng thái tải cho dữ liệu tập được tải bất đồng bộ chưa? [Khoảng trống]
- [ ] CHK006 - Có thể đo lường khách quan các yêu cầu về "thứ bậc thị giác" không? [Khả năng đo lường, Spec §FR-001]
```

**Khác biệt chính:**

- Sai: Kiểm tra hệ thống có hoạt động đúng không.
- Đúng: Kiểm tra các yêu cầu có được viết đúng cách không.
- Sai: Xác minh hành vi.
- Đúng: Xác thực chất lượng yêu cầu.
- Sai: "Nó có thực hiện X không?"
- Đúng: "X đã được quy định rõ chưa?"

## Kiểm tra sau khi thực thi

**Kiểm tra các hook mở rộng (sau khi tạo danh sách kiểm tra)**:
Kiểm tra xem `.specify/extensions.yml` có tồn tại ở thư mục gốc của dự án hay không.
- Nếu có, đọc tệp và tìm các mục trong khóa `hooks.after_checklist`.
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
