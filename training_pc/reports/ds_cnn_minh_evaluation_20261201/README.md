# Kết quả thử DS-CNN trên các file dư

- Đúng top-1: **14/15 (93.33%)**.
- PCM duy nhất: 10; đúng 9/10.
- Đúng và vượt ngưỡng 0.601562: 7/15.
- Đã tái trích xuất bằng native C từ từng WAV, khớp feature lưu sẵn.
- Không train hoặc chỉnh ngưỡng bằng tập này. Đây không phải đánh giá đủ 8 lớp.
- Chưa có lịch sử training của model để xác nhận các mẫu này chưa từng được dùng khi train/chọn model.

| File nguồn | Nhãn thật | Dự đoán | Xác suất | Đúng | Qua ngưỡng |
|---|---|---|---:|---|---|
| BAT_DEN/BAT_DEN_0039.wav | BAT_DEN | BAT_DEN | 0.398438 | True | False |
| BAT_DEN/BAT_DEN_0046 - Sao chép (2).wav | BAT_DEN | BAT_DEN | 0.726562 | True | True |
| BAT_DEN/BAT_DEN_0046 - Sao chép.wav | BAT_DEN | BAT_DEN | 0.726562 | True | True |
| BAT_DEN/BAT_DEN_0046.wav | BAT_DEN | BAT_DEN | 0.726562 | True | True |
| BAT_DEN/BAT_DEN_0051.wav | BAT_DEN | UNKNOWN | 0.628906 | False | True |
| BAT_DEN/BAT_DEN_0052.wav | BAT_DEN | BAT_DEN | 0.675781 | True | True |
| BAT_DEN/BAT_DEN_0054.wav | BAT_DEN | BAT_DEN | 0.464844 | True | False |
| TANG_DO_SANG/TANG_DO_SANG_0019.wav | TANG_DO_SANG | TANG_DO_SANG | 0.828125 | True | True |
| TANG_DO_SANG/TANG_DO_SANG_0023.wav | TANG_DO_SANG | TANG_DO_SANG | 0.574219 | True | False |
| TANG_DO_SANG/TANG_DO_SANG_0027 - Sao chép (2).wav | TANG_DO_SANG | TANG_DO_SANG | 0.445312 | True | False |
| TANG_DO_SANG/TANG_DO_SANG_0027 - Sao chép (3).wav | TANG_DO_SANG | TANG_DO_SANG | 0.445312 | True | False |
| TANG_DO_SANG/TANG_DO_SANG_0027 - Sao chép.wav | TANG_DO_SANG | TANG_DO_SANG | 0.445312 | True | False |
| TANG_DO_SANG/TANG_DO_SANG_0027.wav | TANG_DO_SANG | TANG_DO_SANG | 0.445312 | True | False |
| TANG_DO_SANG/TANG_DO_SANG_0031.wav | TANG_DO_SANG | TANG_DO_SANG | 0.609375 | True | True |
| TANG_DO_SANG/TANG_DO_SANG_0039.wav | TANG_DO_SANG | TANG_DO_SANG | 0.789062 | True | True |

## Bảng nhầm lẫn

Hàng là nhãn thật, cột là dự đoán. Hàng toàn zero là lớp không có mẫu test.

| Nhãn thật | BAT_DEN | TAT_DEN | TANG_DO_SANG | GIAM_DO_SANG | MO_REM | DONG_REM | UNKNOWN | SILENCE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| BAT_DEN | 6 | 0 | 0 | 0 | 0 | 0 | 1 | 0 |
| TAT_DEN | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| TANG_DO_SANG | 0 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| GIAM_DO_SANG | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| MO_REM | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| DONG_REM | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| UNKNOWN | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| SILENCE | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Model SHA256: d9826fba0db8e0ece779073d59734298dffed629419feebee294c19277fbe18f

Runtime: TensorFlow Lite Interpreter trên PC; chưa chạy MCU.
API: https://www.tensorflow.org/api_docs/python/tf/lite/Interpreter
