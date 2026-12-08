---
name: "speckit-clarify"
description: "Xác định các phần chưa được đặc tả đầy đủ trong đặc tả tính năng hiện tại bằng cách đặt tối đa 5 câu hỏi làm rõ có trọng tâm cao, rồi ghi câu trả lời vào đặc tả."
compatibility: "Yêu cầu cấu trúc dự án spec-kit có thư mục .specify/"
metadata:
  author: "github-spec-kit"
  source: "templates/commands/clarify.md"
  version: "1.4.8"
---


## Nội dung người dùng nhập

```text
$ARGUMENTS
```

Bạn **PHẢI** xem xét nội dung người dùng nhập trước khi tiếp tục (nếu không để trống).

## Kiểm tra trước khi thực thi

**Kiểm tra các hook mở rộng (trước khi làm rõ)**:
- Kiểm tra xem `.specify/extensions.yml` có tồn tại ở thư mục gốc của dự án hay không.
- Nếu có, đọc tệp và tìm các mục trong khóa `hooks.before_clarify`.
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

    Chờ kết quả của lệnh hook trước khi tiếp tục đến Đề cương.
    ```
    Sau khi xuất khối trên, bạn PHẢI thực sự gọi hook và chờ hook hoàn tất rồi mới tiếp tục. Hãy chạy theo cách bạn sẽ tự chạy lệnh đó trong agent/phiên này (cách gọi có thể khác mã `{command}` nguyên văn ở trên, ví dụ agent ở chế độ skills chạy lệnh dưới dạng `/skill:speckit-...` hoặc `$speckit-...`). Chỉ xuất khối trên không có nghĩa là hook đã được chạy.
- Nếu không có hook nào được đăng ký hoặc `.specify/extensions.yml` không tồn tại, hãy âm thầm bỏ qua.

## Đề cương

Mục tiêu: Phát hiện và giảm bớt điểm mơ hồ hoặc quyết định còn thiếu trong đặc tả tính năng đang dùng, đồng thời ghi trực tiếp các nội dung làm rõ vào tệp spec.

Lưu ý: Quy trình làm rõ này cần được chạy (và hoàn tất) TRƯỚC KHI gọi `/speckit-plan`. Nếu người dùng nói rõ rằng họ bỏ qua bước làm rõ (ví dụ: một đợt thăm dò), bạn có thể tiếp tục nhưng phải cảnh báo rằng nguy cơ phải làm lại ở các bước sau sẽ tăng.

Các bước thực thi:

1. Chạy `.specify/scripts/powershell/check-prerequisites.ps1 -Json -PathsOnly` từ thư mục gốc repo **một lần** (chế độ kết hợp `--json --paths-only` / `-Json -PathsOnly`). Phân tích các trường tối thiểu trong JSON:
   - `FEATURE_DIR`
   - `FEATURE_SPEC`
   - (Có thể lấy thêm `IMPL_PLAN`, `TASKS` để dùng trong các luồng nối tiếp sau này.)
   - Nếu phân tích JSON thất bại, hãy dừng và hướng dẫn người dùng chạy lại `/speckit-specify` hoặc kiểm tra môi trường nhánh tính năng.
   - Với dấu nháy đơn trong đối số, chẳng hạn "I'm Groot", hãy dùng cú pháp escape: ví dụ 'I'\''m Groot' (hoặc dùng dấu nháy kép nếu có thể: "I'm Groot").

2. **NẾU TỒN TẠI**: Tải `.specify/memory/constitution.md` để đọc các nguyên tắc và ràng buộc quản trị của dự án.

3. Tải tệp spec hiện tại. Thực hiện quét có cấu trúc để tìm điểm mơ hồ và khoảng trống về phạm vi bao phủ theo hệ phân loại sau. Với mỗi danh mục, đánh dấu trạng thái: Rõ / Một phần / Thiếu. Tạo bản đồ phạm vi bao phủ nội bộ để dùng khi ưu tiên (không xuất bản đồ thô, trừ khi sẽ không đặt câu hỏi nào).

   Phạm vi chức năng và hành vi:
   - Mục tiêu cốt lõi của người dùng và tiêu chí thành công.
   - Các tuyên bố rõ ràng về nội dung ngoài phạm vi.
   - Sự khác biệt giữa vai trò/persona của người dùng.

   Lĩnh vực và mô hình dữ liệu:
   - Thực thể, thuộc tính, mối quan hệ.
   - Quy tắc định danh và tính duy nhất.
   - Vòng đời/chuyển đổi trạng thái.
   - Giả định về khối lượng/quy mô dữ liệu.

   Luồng tương tác và UX:
   - Hành trình/trình tự quan trọng của người dùng.
   - Trạng thái lỗi/trống/đang tải.
   - Ghi chú về khả năng truy cập hoặc bản địa hóa.

   Thuộc tính chất lượng phi chức năng:
   - Hiệu năng (độ trễ, mục tiêu thông lượng).
   - Khả năng mở rộng (theo chiều ngang/dọc, giới hạn).
   - Độ tin cậy và tính sẵn sàng (thời gian hoạt động, kỳ vọng khôi phục).
   - Khả năng quan sát (ghi log, chỉ số, tín hiệu tracing).
   - Bảo mật và quyền riêng tư (authN/Z, bảo vệ dữ liệu, giả định về mối đe dọa).
   - Ràng buộc tuân thủ/quy định (nếu có).

   Tích hợp và phần phụ thuộc bên ngoài:
   - Dịch vụ/API bên ngoài và các dạng lỗi.
   - Định dạng nhập/xuất dữ liệu.
   - Giả định về giao thức/quản lý phiên bản.

   Trường hợp biên và xử lý lỗi:
   - Các tình huống bất lợi.
   - Giới hạn tốc độ/điều tiết lưu lượng.
   - Giải quyết xung đột (ví dụ: chỉnh sửa đồng thời).

   Ràng buộc và đánh đổi:
   - Ràng buộc kỹ thuật (ngôn ngữ, lưu trữ, hosting).
   - Các đánh đổi được nêu rõ hoặc phương án đã bị loại bỏ.

   Thuật ngữ và tính nhất quán:
   - Các thuật ngữ chuẩn trong bảng thuật ngữ.
   - Các từ đồng nghĩa cần tránh/thuật ngữ đã lỗi thời.

   Dấu hiệu hoàn thành:
   - Khả năng kiểm thử của tiêu chí chấp nhận.
   - Các chỉ báo có thể đo lường theo kiểu Định nghĩa Hoàn tất (Definition of Done).

   Khác/chỗ giữ chỗ:
   - Dấu TODO/quyết định chưa được giải quyết.
   - Tính từ mơ hồ ("mạnh mẽ", "trực quan") chưa được định lượng.

   Với mỗi danh mục có trạng thái Một phần hoặc Thiếu, hãy thêm một câu hỏi tiềm năng, trừ khi:
   - Việc làm rõ không làm thay đổi đáng kể cách triển khai hoặc chiến lược xác thực.
   - Nội dung chỉ liên quan đến phương pháp triển khai, so sánh ngăn xếp công nghệ hoặc phân rã tác vụ (ghi chú nội bộ).

4. Tạo (nội bộ) hàng đợi câu hỏi làm rõ tiềm năng đã được ưu tiên (tối đa 5). KHÔNG xuất tất cả câu hỏi cùng lúc. Áp dụng các ràng buộc sau:
    - Tối đa 5 câu hỏi trong toàn bộ phiên.
    - Mỗi câu hỏi phải có thể trả lời BẰNG MỘT TRONG HAI CÁCH:
       - Chọn một phương án trắc nghiệm ngắn (2–5 phương án riêng biệt, loại trừ lẫn nhau), HOẶC
       - Trả lời bằng một từ/cụm từ ngắn (nêu rõ giới hạn: "Trả lời trong <=5 từ").
    - Chỉ đưa vào câu hỏi có câu trả lời tác động đáng kể đến kiến trúc, mô hình hóa dữ liệu, phân rã tác vụ, thiết kế kiểm thử, hành vi UX, mức độ sẵn sàng vận hành hoặc xác thực tuân thủ.
    - Cân bằng phạm vi các danh mục: trước tiên xem xét các danh mục chưa giải quyết có tác động cao nhất; tránh đặt hai câu hỏi ít tác động khi vẫn còn một lĩnh vực tác động cao chưa rõ (ví dụ: tình hình bảo mật).
    - Loại trừ các câu hỏi đã được trả lời, sở thích văn phong không quan trọng hoặc chi tiết thực thi ở cấp plan (trừ khi chúng cản trở tính đúng đắn).
    - Ưu tiên nội dung làm rõ giúp giảm nguy cơ phải làm lại về sau hoặc ngăn tiêu chí kiểm thử chấp nhận bị lệch.
    - Nếu còn hơn 5 danh mục chưa được giải quyết, chọn 5 danh mục hàng đầu theo tiêu chí (Tác động * Mức độ chưa chắc chắn).

5. Vòng lặp đặt câu hỏi tuần tự (tương tác):
    - Mỗi lần chỉ đưa ra CHÍNH XÁC MỘT câu hỏi.
    - **Chất lượng cách viết câu hỏi (áp dụng cho mọi câu hỏi, trắc nghiệm hoặc trả lời ngắn):**
       - Bắt đầu bằng `**Question:**`, theo sau là câu hỏi đầy đủ kết thúc bằng `?`. Phần câu hỏi trước dấu `?` phải tự có nghĩa.
       - KHÔNG BAO GIỜ dùng nhãn chủ đề, tiêu đề mục hoặc ID yêu cầu làm nội dung câu hỏi. Ví dụ, `Acceptance device/runtime matrix (FR-023)` là KHÔNG HỢP LỆ — đây là nhãn, không phải câu hỏi.
       - Sau dấu `?`, hậu tố duy nhất được phép là ID yêu cầu/câu hỏi tùy chọn đặt trong ngoặc đơn. Định dạng chính xác: `**Question:** <interrogative>?` hoặc `**Question:** <interrogative>? (FR-023)`. Không bao giờ đặt ID trước dấu `?`, và không bao giờ chỉ dùng ID (kèm hoặc không kèm nhãn chủ đề) làm nội dung câu hỏi.
       - Ngay sau dòng câu hỏi, thêm một câu "Vì sao điều này quan trọng" bằng ngôn ngữ thông thường (nêu tác động đối với việc chấp nhận hoặc phát hành) trước phần khuyến nghị/lựa chọn.
       - Dùng cách diễn đạt đời thường; chỉ dùng thuật ngữ chuyên môn nếu được định nghĩa ngay trong cùng câu. Tự kiểm tra: người chưa biết Spec Kit vẫn phải trả lời được chỉ dựa vào dòng câu hỏi. Câu ngắn gọn thì được, nhưng không dùng nhãn khó hiểu.
    - Với câu hỏi trắc nghiệm:
       - **Phân tích mọi lựa chọn** và xác định **lựa chọn phù hợp nhất** dựa trên:
          - Thực tiễn tốt nhất cho loại dự án.
          - Mẫu hình phổ biến trong các cách triển khai tương tự.
          - Giảm thiểu rủi ro (bảo mật, hiệu năng, khả năng bảo trì).
          - Mức độ phù hợp với mục tiêu hoặc ràng buộc rõ ràng của dự án trong spec.
       - Đưa **lựa chọn được khuyến nghị** lên đầu, kèm lý do rõ ràng (1–2 câu giải thích vì sao đây là lựa chọn tốt nhất).
       - Định dạng: `**Recommended:** Option [X] - <reasoning>`
       - Sau đó trình bày tất cả lựa chọn dưới dạng bảng Markdown:

       | Lựa chọn | Mô tả |
       |--------|-------------|
       | A | <Option A description> |
       | B | <Option B description> |
       | C | <Option C description> (add D/E as needed up to 5) |
       | Short | Đưa ra câu trả lời ngắn khác (<=5 từ) (Chỉ thêm nếu phù hợp với phương án trả lời tự do) |

       - Sau bảng, thêm: `Bạn có thể trả lời bằng chữ cái của phương án (ví dụ: "A"), chấp nhận đề xuất bằng cách nói "yes" hoặc "recommended", hoặc đưa ra câu trả lời ngắn của riêng bạn.`
    - Với kiểu trả lời ngắn (không có lựa chọn riêng biệt có ý nghĩa):
       - Đưa ra **câu trả lời gợi ý** dựa trên thực tiễn tốt nhất và ngữ cảnh.
       - Định dạng: `**Suggested:** <your proposed answer> - <brief reasoning>`
       - Sau đó xuất: `Định dạng: Trả lời ngắn (<=5 từ). Bạn có thể chấp nhận gợi ý bằng cách nói "yes" hoặc "suggested", hoặc đưa ra câu trả lời của riêng mình.`
    - Sau khi người dùng trả lời:
       - Nếu người dùng trả lời "yes", "recommended" hoặc "suggested", hãy dùng nội dung khuyến nghị/gợi ý đã nêu trước đó làm câu trả lời.
       - Nếu không, hãy xác thực rằng câu trả lời khớp với một lựa chọn hoặc nằm trong giới hạn <=5 từ.
       - Nếu câu trả lời mơ hồ, hãy yêu cầu làm rõ nhanh (vẫn tính là cùng câu hỏi; không chuyển sang câu tiếp theo).
       - Khi câu trả lời đã đạt yêu cầu, ghi nhận vào bộ nhớ làm việc (chưa ghi ra đĩa) rồi chuyển sang câu hỏi tiếp theo trong hàng đợi.
    - Dừng đặt câu hỏi khi:
       - Tất cả điểm mơ hồ quan trọng đã được giải quyết sớm (các mục còn lại trong hàng đợi không còn cần thiết), HOẶC
       - Người dùng báo đã hoàn tất ("done", "good", "no more"), HOẶC
       - Đã đặt đủ 5 câu hỏi.
    - Không tiết lộ trước các câu hỏi còn chờ trong hàng đợi.
    - Nếu ngay từ đầu không có câu hỏi hợp lệ nào, hãy báo ngay rằng không có điểm mơ hồ quan trọng.

6. Tích hợp sau MỖI câu trả lời được chấp nhận (cách cập nhật từng bước):
    - Duy trì biểu diễn spec trong bộ nhớ (được tải một lần lúc bắt đầu) cùng nội dung thô của tệp.
    - Với câu trả lời đầu tiên được tích hợp trong phiên này:
       - Đảm bảo có phần `## Clarifications` (nếu chưa có, tạo phần này ngay sau phần ngữ cảnh/tổng quan cấp cao nhất theo mẫu spec).
       - Bên dưới, tạo tiêu đề phụ `### Session YYYY-MM-DD` cho ngày hiện tại nếu chưa có.
    - Ngay sau khi chấp nhận câu trả lời, nối thêm một dòng gạch đầu dòng: `- Q: <question> → A: <final answer>`.
    - Sau đó áp dụng ngay nội dung làm rõ vào (các) phần phù hợp nhất:
       - Điểm mơ hồ về chức năng → Cập nhật hoặc thêm gạch đầu dòng trong Functional Requirements.
       - Tương tác người dùng/sự khác biệt giữa các vai trò → Cập nhật User Stories hoặc mục Actors (nếu có) với vai trò, ràng buộc hoặc tình huống đã làm rõ.
       - Cấu trúc dữ liệu/thực thể → Cập nhật Data Model (thêm trường, kiểu, mối quan hệ) và giữ nguyên thứ tự; ghi ngắn gọn các ràng buộc mới.
       - Ràng buộc phi chức năng → Thêm/sửa tiêu chí có thể đo lường trong Success Criteria > Measurable Outcomes (chuyển tính từ mơ hồ thành chỉ số hoặc mục tiêu cụ thể).
       - Trường hợp biên/luồng bất lợi → Thêm gạch đầu dòng trong Edge Cases / Error Handling (hoặc tạo mục đó nếu mẫu có chỗ giữ chỗ).
       - Mâu thuẫn thuật ngữ → Chuẩn hóa thuật ngữ trong spec; chỉ giữ thuật ngữ cũ nếu cần, bằng cách thêm một lần `(trước đây được gọi là "X")`.
    - Nếu nội dung làm rõ khiến một phát biểu mơ hồ trước đó không còn đúng, hãy thay thế phát biểu đó thay vì lặp lại; không để lại nội dung cũ đã lỗi thời và mâu thuẫn.
    - LƯU tệp spec SAU MỖI LẦN tích hợp để giảm nguy cơ mất ngữ cảnh (ghi đè nguyên tử).
    - Giữ nguyên định dạng: không sắp xếp lại các phần không liên quan; duy trì đúng thứ bậc tiêu đề.
    - Giữ mỗi nội dung làm rõ được chèn ở mức tối thiểu và có thể kiểm thử (tránh diễn giải lan man).

7. Xác thực (thực hiện sau MỖI lần ghi và ở lượt kiểm tra cuối):
   - Phiên Clarifications có chính xác một gạch đầu dòng cho mỗi câu trả lời được chấp nhận (không trùng lặp).
   - Tổng số câu hỏi đã đặt (và được chấp nhận) ≤ 5.
   - Các phần đã cập nhật không còn chỗ giữ chỗ mơ hồ mà câu trả lời mới nhằm giải quyết.
   - Không còn phát biểu cũ mâu thuẫn (quét và loại bỏ các lựa chọn trước đó không còn hợp lệ).
   - Cấu trúc Markdown hợp lệ; chỉ được thêm các tiêu đề mới sau: `## Clarifications`, `### Session YYYY-MM-DD`.
   - Thuật ngữ nhất quán: dùng cùng một thuật ngữ chuẩn trong mọi phần đã cập nhật.

8. Ghi spec đã cập nhật trở lại vào `FEATURE_SPEC`.

9. **Xác thực lại Danh sách kiểm tra Chất lượng Đặc tả** (nếu có):
   - Kiểm tra xem `FEATURE_DIR/checklists/requirements.md` có tồn tại không.
   - Nếu KHÔNG tồn tại, hãy âm thầm bỏ qua bước này.
   - Nếu có:
     1. Đọc tệp danh sách kiểm tra.
     2. Xác định tất cả các dòng ô đánh dấu trong danh sách tác vụ GitHub — những dòng khớp với `- [ ]`, `- [x]` hoặc `- [X]` (không phân biệt hoa thường, chấp nhận khoảng trắng đầu dòng cho mục lồng nhau) nằm ngoài code fence. Bỏ qua mọi nội dung khác (tiêu đề, ghi chú, gạch đầu dòng không phải ô đánh dấu, siêu dữ liệu).
     3. Với mỗi dòng ô đánh dấu, ghi lại trạng thái hiện tại (đã đánh dấu hoặc chưa đánh dấu) và nội dung mục vào danh sách ảnh chụp ban đầu.
     4. Đánh giá lại từng mục ô đánh dấu dựa trên spec **đã cập nhật** (phiên bản vừa lưu ở bước 7).
     5. Với mỗi mục, chỉ cập nhật nếu trạng thái đã đánh dấu/chưa đánh dấu thực sự thay đổi:
        - Nếu mục hiện đã đạt và trước đó chưa đánh dấu: đổi `[ ]` thành `[x]`.
        - Nếu mục hiện không đạt và trước đó đã đánh dấu: đổi `[x]`/`[X]` thành `[ ]`.
        - Nếu trạng thái không đổi: giữ nguyên dấu hiện tại (bảo toàn chữ hoa/thường để tránh khác biệt hình thức).
     6. Lưu tệp danh sách kiểm tra đã cập nhật. **Chỉ thay đổi phần dấu `[ ]`/`[x]` của những dòng ô đánh dấu có trạng thái thay đổi.** Mọi nội dung khác — tiêu đề, siêu dữ liệu, ghi chú, thứ tự dòng, khoảng trắng — phải được giữ nguyên để tránh diff nhiễu.
     7. So sánh ảnh chụp ban đầu với trạng thái hiện tại để lập ba danh sách cho Báo cáo hoàn tất:
        - **Mới đạt**: các mục chuyển từ chưa đánh dấu sang đã đánh dấu.
        - **Thoái lui**: các mục chuyển từ đã đánh dấu sang chưa đánh dấu.
        - **Vẫn chưa đánh dấu**: các mục vẫn chưa được đánh dấu.
     8. Ghi lại số mục đạt trước/sau dưới dạng số ô đã đánh dấu/tổng số ô (ví dụ: "12/16 → 15/16 mục đạt").

Quy tắc hành vi:

- Nếu không phát hiện điểm mơ hồ đáng kể (hoặc mọi câu hỏi tiềm năng đều ít tác động), hãy trả lời: "Không phát hiện điểm mơ hồ quan trọng nào cần làm rõ chính thức." và đề xuất tiếp tục.
- Nếu thiếu tệp spec, hướng dẫn người dùng chạy `/speckit-specify` trước (không tạo spec mới tại đây).
- Không bao giờ đặt quá 5 câu hỏi tổng cộng (các lần hỏi lại để làm rõ cùng một câu không tính là câu hỏi mới).
- Tránh đặt câu hỏi suy đoán về ngăn xếp công nghệ, trừ khi thiếu thông tin đó khiến chức năng không rõ ràng.
- Tôn trọng tín hiệu dừng sớm của người dùng ("stop", "done", "proceed").
- Nếu không đặt câu hỏi nào vì đã bao phủ đầy đủ, hãy xuất bản tóm tắt phạm vi bao phủ ngắn gọn (mọi danh mục đều Rõ), sau đó đề xuất chuyển tiếp.
- Nếu đã dùng hết giới hạn mà vẫn còn danh mục tác động cao chưa giải quyết, hãy nêu rõ chúng trong mục Hoãn lại kèm lý do.

Ngữ cảnh để ưu tiên: $ARGUMENTS

## Hook bắt buộc sau khi thực thi

**Bạn PHẢI hoàn tất phần này trước khi báo cáo hoàn thành với người dùng.**

Kiểm tra xem `.specify/extensions.yml` có tồn tại ở thư mục gốc của dự án hay không.
- Nếu không tồn tại hoặc không đăng ký hook nào trong `hooks.after_clarify`, chuyển đến Báo cáo hoàn tất.
- Nếu có, đọc tệp và tìm các mục trong khóa `hooks.after_clarify`.
- Nếu không thể phân tích cú pháp YAML hoặc YAML không hợp lệ, không được âm thầm bỏ qua: hãy cho người dùng biết không thể đọc `.specify/extensions.yml` (bao gồm lỗi phân tích cú pháp) và chưa kiểm tra hook nào, kể cả các hook bắt buộc (`optional: false`) được đăng ký tại đó; sau đó tiếp tục đến Báo cáo hoàn tất.
- Loại bỏ các hook có `enabled` được đặt rõ ràng thành `false`. Mặc định xem hook không có trường `enabled` là được bật.
- Với mỗi hook còn lại, **không** diễn giải hoặc đánh giá biểu thức `condition` của hook:
  - Nếu hook không có trường `condition`, hoặc trường này là null/rỗng, xem hook là có thể thực thi.
  - Nếu hook định nghĩa `condition` không rỗng, bỏ qua hook và để phần triển khai HookExecutor đánh giá điều kiện.
- Khi tạo lệnh gọi từ tên lệnh của hook, thay dấu chấm (`.`) bằng dấu gạch nối (`-`). Ví dụ: `speckit.git.commit` → `/speckit-git-commit`.
- Với mỗi hook có thể thực thi, xuất nội dung sau dựa trên cờ `optional`:
  - **Hook bắt buộc** (`optional: false`) — **Bạn PHẢI xuất `EXECUTE_COMMAND:` cho từng hook bắt buộc**:
    ```
    ## Hook mở rộng

    **Hook tự động**: {extension}
    Đang thực thi: `/{command}`
    EXECUTE_COMMAND: {command}
    ```
    Sau khi xuất khối trên, bạn PHẢI thực sự gọi hook và chờ hook hoàn tất rồi mới tiếp tục. Hãy chạy theo cách bạn sẽ tự chạy lệnh đó trong agent/phiên này (cách gọi có thể khác mã `{command}` nguyên văn ở trên, ví dụ agent ở chế độ skills chạy lệnh dưới dạng `/skill:speckit-...` hoặc `$speckit-...`). Chỉ xuất khối trên không có nghĩa là hook đã được chạy.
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

Báo cáo hoàn tất (sau khi kết thúc vòng đặt câu hỏi hoặc dừng sớm):
- Số câu hỏi đã đặt và được trả lời.
- Đường dẫn đến spec đã cập nhật.
- Các phần đã chỉnh sửa (liệt kê tên).
- Trạng thái danh sách kiểm tra chất lượng spec (nếu đã xác thực lại `FEATURE_DIR/checklists/requirements.md`): nêu số mục đạt trước/sau (ví dụ: "Danh sách kiểm tra Chất lượng Đặc tả: 12/16 → 15/16 mục đạt") và liệt kê mọi mục thay đổi trạng thái — gồm mục mới được đánh dấu (chưa đánh dấu → đã đánh dấu) và mục thoái lui (đã đánh dấu → chưa đánh dấu). Nếu còn mục chưa đánh dấu, liệt kê chúng là những nội dung cần chú ý.
- Bảng tóm tắt phạm vi bao phủ, liệt kê từng danh mục trong hệ phân loại cùng Trạng thái: Đã giải quyết (trước đó Một phần/Thiếu và đã xử lý), Hoãn lại (vượt giới hạn câu hỏi hoặc nội dung còn lại chỉ liên quan đến phương pháp triển khai, so sánh ngăn xếp công nghệ hay phân rã tác vụ), Rõ (đã đủ), Còn tồn tại (vẫn Một phần/Thiếu nhưng ít tác động).
- Nếu còn mục Còn tồn tại hoặc Hoãn lại, hãy khuyến nghị nên tiếp tục đến `/speckit-plan` hay chạy lại `/speckit-clarify` sau này khi đã có plan.
- Lệnh tiếp theo được đề xuất.

## Hoàn tất khi

- [ ] Đã xác định các điểm mơ hồ trong spec và tích hợp nội dung làm rõ vào tệp spec.
- [ ] Đã xác thực lại danh sách kiểm tra chất lượng spec dựa trên spec đã cập nhật (nếu `FEATURE_DIR/checklists/requirements.md` tồn tại).
- [ ] Đã kích hoạt hoặc bỏ qua các hook mở rộng theo quy tắc trong phần Hook bắt buộc sau khi thực thi ở trên.
- [ ] Đã báo cáo hoàn tất cho người dùng, gồm câu hỏi và câu trả lời, các phần đã chỉnh sửa, trạng thái danh sách kiểm tra và tóm tắt phạm vi bao phủ.
