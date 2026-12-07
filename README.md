# Edge AI Keyword Spotting Dataset

Repository này tách phần firmware Silicon Labs và phần phát triển model trên PC:

```text
.
├── firmware/     # Project Simplicity Studio cho EFR32MG26 / BRD2608A
└── training_pc/  # Thu dữ liệu, train/evaluate TensorFlow/Keras, export TFLite
```

## Quy trình dự án

```text
BRD2608A microphone
  -> EFR32 sl_mic_* thu PCM theo yêu cầu từ PC
  -> VCOM truyền packet có sequence, ACK và CRC
  -> GUI lưu WAV vào training_pc/data/dataset/<LABEL>/
  -> train/evaluate TensorFlow/Keras trên PC
  -> convert và lượng tử hóa INT8 TFLite
  -> tích hợp model KWS của nhóm ở giai đoạn sau
```

Simplicity SDK cung cấp board, MicriumOS, VCOM và microphone I2S/DMA hiện có.
Firmware hiện chỉ là recorder: không nạp model `on`/`off`, không chạy inference
và không điều khiển LED. TensorFlow/Keras được dùng để train trên PC.

## Bắt đầu

- Xem [firmware/tailieu/architecture.md](firmware/tailieu/architecture.md) để hiểu các phần và luồng
  tổng thể của project.
- Xem [firmware/tailieu/agent-tooling.md](firmware/tailieu/agent-tooling.md) để cấu hình Copilot skills,
  coding instructions và Silicon Labs Knowledge Base MCP.
- Xem [firmware/tailieu/README.md](firmware/tailieu/README.md) để tra cứu tài liệu
  Embedded C, RTOS và các tài liệu dự án.
- Xem [firmware/readme.md](firmware/readme.md) để biết firmware recorder và các
  component Silicon Labs được giữ lại.
- Xem [training_pc/README.md](training_pc/README.md) để biết cấu trúc dữ liệu và
  pipeline train model trên PC.
- Xem [training_pc/tools/audio_capture/README.md](training_pc/tools/audio_capture/README.md)
  để cài và chạy GUI thu WAV qua VCOM.

## Trạng thái

Recording Mode không tự chạy khi khởi động. Danh sách class hiện tại gồm đúng
`BAT_DEN`, `TAT_DEN`, `TANG_DO_SANG`, `GIAM_DO_SANG`, `MO_REM`, `DONG_REM`,
`UNKNOWN` và `SILENCE`. Chưa có WAV thu từ board vì chưa xác minh trên phần
cứng.
