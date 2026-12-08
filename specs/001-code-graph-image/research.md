# Research: Code Graph Image

## Decision 1: Phạm vi thể hiện

**Decision**: Tạo sơ đồ kiến trúc/luồng dữ liệu cấp cao cho `firmware/` và `training_pc/`. Hiển thị các thành phần do project quản lý; không mở rộng thành call graph hoặc đồ thị toàn bộ file SDK/autogen.

**Rationale**: Người dùng chọn graph kiến trúc toàn repository. README hiện hành mô tả luồng Recorder → VCOM → PC và nói rõ project inference example riêng, nên đây là mức phù hợp để hình vẫn đọc được.

**Alternatives considered**:
- Call graph từng hàm: ngoài phạm vi đã chọn và dễ bị lẫn với symbol/mã sinh của SDK.
- Đồ thị include/import của từng file: thể hiện quan hệ source nhưng không làm rõ pipeline sản phẩm mà người dùng cần.
- Thêm cả `autogen/` và SDK: tăng số node lớn, không thuộc mã do nhóm quản lý.

## Decision 2: Nội dung graph và bằng chứng

**Decision**: Vẽ nhánh Recorder từ microphone qua VCOM tới GUI/WAV, rồi tới native Silicon Labs feature extraction, dataset/package và huấn luyện/đánh giá trên PC. Vẽ project inference example `on/off` và LED thành nhánh tách biệt. Đánh dấu model KWS mới là PC-side thử nghiệm/chưa tích hợp MCU.

**Rationale**: Root README, `firmware/readme.md`, `firmware/recorder/README.md`, `training_pc/README.md` và README của feature extraction nêu rõ các module, dữ liệu và giới hạn tích hợp.

**Alternatives considered**:
- Nối model PC trực tiếp tới Recorder như đường chạy hiện hành: bị loại vì README khẳng định model KWS mới chưa tích hợp/chưa xác nhận chạy trên MCU.
- Gộp inference example và Recorder thành một target: trái với project layout và constitution.

## Decision 3: Tạo ảnh

**Decision**: Tạo một PNG tĩnh tại `output/code-graph.png` bằng `System.Drawing` trên Windows, không cài package và không thêm script tái tạo vào repo.

**Rationale**: Kiểm tra môi trường cho thấy Windows `System.Drawing` tạo bitmap được; Graphviz CLI, Python `graphviz` và Pillow không có. Người dùng chọn một ảnh tĩnh, không yêu cầu tool tái tạo, nên thêm dependency không cần thiết.

**Alternatives considered**:
- Cài Graphviz/Pillow: không cần thiết cho một sơ đồ tĩnh và làm tăng thay đổi môi trường.
- Chỉ tạo Mermaid/Markdown: không đáp ứng đầu ra ảnh PNG đã chọn.

## Evidence used

- `README.md`: luồng tổng quan BRD2608A → Recorder → VCOM → GUI/WAV → PC train/evaluate; firmware hiện tại chỉ là Recorder.
- `firmware/readme.md`: Recorder và project inference example là hai project riêng.
- `firmware/recorder/README.md`: PCM, Micrium task/service, API microphone, VCOM packet và component SDK.
- `training_pc/README.md`: feature frontend Silicon Labs, normalization, gói compact, số lượng mẫu và trạng thái model.
- `training_pc/tools/feature_extraction/README.md`: native C/C++ frontend, Python orchestration, build host và giới hạn integration.
- `training_pc/tools/audio_capture/README.md`: GUI lưu WAV và protocol VCOM.
- Runtime probe trên Windows: `System.Drawing.Bitmap` được tạo thành công; không cần cài thêm thư viện.
