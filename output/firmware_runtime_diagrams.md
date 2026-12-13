# Sơ đồ runtime firmware hiện tại

Các hình SVG bên dưới được dựng từ call graph CodeGraph, source firmware và model parameters đang được generate. Có thể mở trực tiếp bằng trình duyệt hoặc VS Code; SVG là vector nên phóng to không vỡ hình.

1. [Cấu trúc code và call graph](firmware_runtime_01_code_structure.svg)
2. [Task và phối hợp runtime](firmware_runtime_02_tasks.svg)
3. [Luồng microphone đến LED](firmware_runtime_03_audio_to_led.svg)
4. [Timing và task blocking](firmware_runtime_04_timing_and_blocking.svg)

## Timing đã xác minh

- Metadata model `keyword_spotting_on_off_v2` đặt `latency_ms = 200`; task dùng giá trị đó làm chu kỳ delay trước bước cập nhật feature/inference. Đây là chu kỳ cấu hình, không phải phép đo thời gian inference trên board.
- Microphone được cấu hình mono 16 kHz. Callback chunk 512 mẫu tương đương khoảng 32 ms; ring buffer có 16.384 mẫu, tương đương khoảng 1,024 giây.
- Cửa sổ frontend là 1.000 ms, frame 20 ms, bước 10 ms, 68 Mel; mỗi lần inference lấy dữ liệu feature mới nhất được giữ trong buffer frontend.
- Khi có lệnh `on`, `process_output()` gọi `sinwave_step()` ngay trong task inference. Vòng blink có 3 × 20 bước, mỗi bước chờ 50 ms: ít nhất 3 giây delay cộng thời gian chạy 60 blink-model inference. Trong thời gian đó task không quay lại cập nhật feature hoặc chạy KWS.
- Callback microphone tiếp tục đẩy chunk vào ring buffer; dung lượng ring chỉ khoảng 1,024 giây. Vì source frontend không thể hiện xử lý overrun, dữ liệu có thể bị ghi đè khi task bận quá lâu. Cần đo và xác minh trên board để xác định mức mất dữ liệu thực tế.

## Giới hạn

Sơ đồ phản ánh demo inference `on/off` hiện có, không khẳng định model KWS mới đã được tích hợp. Thời gian xử lý feature, KWS inference, jitter scheduler, context callback, và latency end-to-end chưa được đo bằng trace trên EFR32MG26.

## Nguồn chính

- `firmware/main.c`, `firmware/app.c`, `firmware/voice_control_light.cc`
- `firmware/config/voice_control_light_config.cc`
- `firmware/autogen/keyword_spotting_on_off_v2_generated_parameters.h`
- `firmware/config/sl_fe_audio_keyword_spotting_on_off_v2_config.h`
- SDK đã resolve: `feature_generator/audio/src/sl_fe_audio.c`
