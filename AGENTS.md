<!-- silabs_autogen:start version=1.2.0 -->
## Silicon Labs AI-SDK usage instructions
Silicon Labs AI-SDK is a collection of MCP tools, Agent Skills, and project-aware context for embedded software development. It provides an end-to-end framework for AI agents for understanding projects, answering Silicon Labs–specific questions, debugging, code generation, and iterative feature development.

For any task involving Silicon Labs products, SDKs, tooling, documentation, or project-specific workflows, use Silicon Labs Agent Skills and MCP tools before relying on model knowledge, handwritten code, or shell commands.

Never modify the contents of the autogen directory directly, as those changes may be overwritten when the project is regenerated.

**Never** delete a project or workspace folder. Even when struggling with using a tool, deleting an entire project or workspace is absolutely *never* an acceptable solution.


When a tool offers structured output, request it and parse that instead of scraping human-readable tables or prose.
Keep output minimal for agent-driven runs, and avoid verbose or debug flags unless diagnosing a failure.
Pass only flags and parameters the tool actually documents. Check its own help or schema before assuming one exists, and keep agent-driven output small: ask for the narrowest result that answers the question.


### Required execution order for every Silicon Labs task
1. Check whether a suitable Agent Skill exists.
2. If one or more suitable Agent Skills exist, use the most appropriate one.
3. Otherwise, check whether an MCP tool can perform the task.
4. If one or more suitable MCP tools exist, use the most appropriate one.
5. Only if neither is available, use shell commands or handwritten code.
6. Explain why manual work was necessary.

### Silicon Labs Knowledgebase
The AI-SDK includes a RAG knowledge base with Silicon Labs documentation and other relevant knowledge.

Use facts already available in the current workspace context. When exact installed-SDK symbols or resolved project facts are missing, prefer `local_code_search` or `slc_project_search` over cloud documentation. Batch related unknowns in one call and stop searching once the needed facts are established. Use knowledge-base documentation search for conceptual guidance, migration explanations, cross-version questions, or gaps left by local results. Continue to follow applicable Agent Skills.

For `silabs-knowledge-base` tools, pass only parameters listed in each tool's MCP schema. `silabs_ai_sdk_search_docs` accepts **`query` only**.
<!-- silabs_autogen:end -->

## Kiến trúc tổng thể

Project nhắm EFR32MG26B510F3200IM68 trên BRD2608A, dùng Simplicity SDK 2026.6.2, AI/ML 3.0.2 và MicriumOS. Firmware chính trong `firmware/` đã loại bỏ hoàn toàn các model demo `on/off` + `blink` cũ và tích hợp mô hình Google Micro Speech INT8 (`yes`/`no`, `micro_speech_quantized.tflite`) biên dịch trên phần cứng MVPv1, đồng bộ hai chiều với dịch vụ BLE GATT (`EFR32 VoiceLED`) và giao diện Python GUI (`gui/`). CMake GCC và Simplicity Studio mặc định build trực tiếp firmware `YES/NO + BLE` này.

README.md và các mục điều phối bên dưới mô tả trạng thái project và giới hạn tích hợp. Rule firmware nằm trong `.github/instructions/`; skill project nằm trong `skills/`. Sơ đồ hệ thống: [PDF](firmware/tailieu/S%C6%A1%20%C4%91%E1%BB%93%20h%E1%BB%87%20th%E1%BB%91ng.pdf).

## Quy trình bắt buộc cho agent

Trước mỗi công việc:

1. Đọc file này và `README.md` để nắm trạng thái project cùng luồng dữ liệu.
2. Xác định module bị ảnh hưởng; đọc `AGENTS.md` trong module đó, hiện tại là `firmware/AGENTS.md`.
3. Trước khi đọc hoặc sửa code, dùng CodeGraph MCP (`codegraph_explore`) để tìm symbol, call graph và source liên quan. Nếu symbol/file không có trong index hoặc kết quả bị lược, bổ sung bằng tìm kiếm và đọc source trực tiếp.
4. Với code, mở instruction áp dụng trong `.github/instructions/` trước khi sửa.
5. Khi task có thể cần workflow chuyên biệt, duyệt `skills/` và tìm `<skill-name>.md`; đọc file skill phù hợp trước khi làm. Skill project hiện có:
   - `skills/html-report.md`: chỉ dùng khi cần tạo báo cáo HTML.
   - `skills/excel-planner.md`: chỉ dùng khi cần tạo kế hoạch
   workbook Excel.
   Chỉ dùng skill phù hợp; các lệnh `/speckit-*` dùng skill tương ứng trong `.github/skills/`.
6. Đọc tài liệu kỹ thuật được module AGENT yêu cầu. Nếu không có skill chuyên biệt phù hợp, làm theo instruction trong repository và nêu rõ giới hạn còn lại.
7. Kiểm tra đúng đầu ra cần thay đổi; không suy ra hành vi trên board chỉ từ việc build thành công.

## Điều phối theo module

### Firmware

- Đọc `firmware/AGENTS.md` và `.github/instructions/firmware.instructions.md`.
- Khi sửa C cấp thấp, ISR, buffer, đồng bộ hoặc bộ nhớ, xác minh theo compiler, MCU và SDK thực tế; tài liệu ví dụ nền là
  [tài liệu Embedded C](firmware/tailieu/Embedded%20C%20cho%20MCU%20IoT%20%E2%80%93%20Training%202%20tie%CC%82%CC%81ng.html).
  Chỉ áp dụng nguyên tắc chung, không chép API/địa chỉ/thông số của MCU khác sang EFR32.
- Khi sửa task, ISR, synchronization, timer, delay hoặc cấu hình MicriumOS, đọc manual `firmware/tailieu/micrium.pdf` khi cần tra API và xác minh cấu hình thực tế. Firmware dùng MicriumOS; không thay bằng API FreeRTOS.
- Trước thay đổi project, kiểm tra `.slcp`, CMake source/configuration và đúng target. Không chỉnh `firmware/autogen/`; sửa cấu hình nguồn rồi regenerate.
- Khi tích hợp model, đối chiếu metadata triển khai, tensor, dtype, quantization, frontend,normalization, nhãn và ngân sách RAM với đúng target.

### Tài liệu và workflow

- `README.md` và file này giữ thông tin tổng quan cùng điều phối module.
- `.github/instructions/` giữ rule firmware tự áp dụng theo file; đọc instruction phù hợp trước khi sửa code.
- `skills/<skill-name>.md` giữ workflow riêng của project. Duyệt `skills/`, chọn theo mô tả và đọc file trước khi thực hiện workflow.
- `.github/skills/` giữ các workflow Spec Kit và slash-command của Copilot.
- `firmware/tailieu/` giữ PDF kỹ thuật và tài liệu tham khảo HTML; AGENTS điều phối khi cần tra nguồn.
- Nội dung trong vùng `silabs_autogen` và `firmware/autogen/` do công cụ quản lý; không sửa tay
  vùng/file sinh tự động.

### Sơ đồ trách nhiệm của file hướng dẫn

- `AGENTS.md`: kiến trúc toàn project và điều phối agent tới đúng module.
- `firmware/AGENTS.md` và AGENT gần nhất khác: rule theo module, tài liệu bắt buộc và cách kiểm chứng.
- `.github/instructions/`: instruction tự áp dụng theo pattern file; giữ rule ngắn, không sao chép toàn bộ tài liệu kỹ thuật vào đây.
- `skills/<name>.md`: workflow theo nhiệm vụ; tìm trong `skills/` và chỉ đọc/nạp skill phù hợp.
- `.github/skills/`: chỉ giữ skill Spec Kit cần cho các lệnh `/speckit-*`.
- `firmware/tailieu/`: tài liệu tham khảo và nguồn kỹ thuật; AGENTS điều phối khi nào agent phải đọc chúng.

## Hướng dẫn Silicon Labs bổ sung

[Xem firmware/autogen/AGENTS-SLAB.md](firmware/autogen/AGENTS-SLAB.md)
