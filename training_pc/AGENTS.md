# Hướng dẫn agent cho training_pc

Đọc root `AGENTS.md` và `README.md` để nắm trạng thái tổng thể trước khi sửa. Đọc
`../rules/coding-convention.md` trước khi sửa code. Khi sửa code, đọc thêm
`.github/instructions/training-pc.instructions.md`; nếu task khớp skill trong `../skills/` hoặc môi
trường, đọc/nạp skill tương ứng.

## Phạm vi và luồng dữ liệu

- `tools/audio_capture/` nhận PCM từ firmware Recorder qua VCOM và lưu WAV.
- `tools/feature_extraction/` kiểm tra WAV, gọi frontend C/C++ của Silicon Labs, chuẩn hóa feature
  và đóng gói dữ liệu.
- Model được huấn luyện/đánh giá trên PC. Firmware inference hiện chưa xác nhận model DS-CNN KWS mới
  trên MCU.

## Hợp đồng dữ liệu

- Trước khi đổi preprocessing, label mapping, shape hoặc dtype, đọc `README.md`,
  `config/training_input_contract.json` và metadata của model/bộ dataset liên quan.
- Dataset hiện hành:
  - `data/processed/kws_all_normalized_20261130_compact/`: 551 mẫu nguồn, feature tensor
    [551,199,68].
  - `data/processed/kws_train70_normalized_20261130_compact/`: 596 hàng train và 15 hàng evaluation;
    hàng oversampling trong X/y dùng lại WAV nguồn.
- Feature gộp trong tensor X; không kỳ vọng mỗi mẫu có một file `.npy` riêng. WAV nguồn chỉ lưu một
  lần. Các gói normalized cũ đã bị xóa.
- Không đổi nhãn, bỏ mẫu, tái chuẩn hóa hoặc đổi thứ tự dữ liệu nếu không có yêu cầu rõ ràng. Giữ
  metadata, manifest, checksum và nguồn gốc dữ liệu đồng bộ.
- Không ghi đè dataset đã xử lý. Tạo output mới và kiểm tra nó bằng validator trước khi cập nhật tài
  liệu/defaults.

## Kiểm thử và báo cáo

- Chạy test hẹp nhất phù hợp với thay đổi; với thay đổi pipeline, validate feature, labels,
  normalization, split, WAV và checksum.
- Không trình bày kết quả PC như bằng chứng phần cứng. Ghi rõ dataset/model, command, giới hạn và
  trạng thái xác minh.
- README trong từng tool hoặc dataset là hướng dẫn thao tác chi tiết; cập nhật README tương ứng khi
  đổi cấu trúc hoặc luồng dữ liệu.
