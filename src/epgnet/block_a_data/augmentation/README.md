# A2 · Tăng cường dữ liệu sim2real

**Mục đích:** thu hẹp khoảng cách giữa ECG mô phỏng và ECG thực. Chỉ áp cho mô phỏng, **trước** M1, ngay trong dataloader.

| Kiểu | Phạm vi | Xác suất |
|---|---|---|
| Nhiễu thực NSTDB (bw, em, ma) | SNR 6–24 dB | 0,8 |
| Nhiễu Gauss trắng | 20–30 dB | 0,5 |
| Nhiễu điện lưới | 50/60 Hz, 0,01–0,05 mV | 0,2 |
| Lệch điện cực trước tim | Trộn tuyến tính lead kề, ví dụ `V2' = 0,85·V2 + 0,15·V3` | 0,5 |
| Biên độ | ×0,8–1,2 toàn cục, ×0,9–1,1 từng lead | 0,5 |
| Thời gian | Dịch ±10 ms, co giãn ±5% | 0,3 |

**Quy tắc:** đích của `L_fwd` với dữ liệu mô phỏng là ECG **sạch** (trước khi thêm nhiễu).

**Cấu hình:** `configs/data/augmentation.yaml`. **Dữ liệu nhiễu:** `data/raw/nstdb/`.

**Biến đổi thời gian** áp cho cả đầu vào, ECG sạch và nhãn (a, r); các phép khác chỉ áp cho đầu vào. Nhiễu đặt ở 9 điện cực rồi qua ma trận chuyển đạo, nên III = II − I vẫn đúng.

## File
`noise.py`, `lead_mixing.py`, `amplitude_time.py`, `compose.py`.

## Ablation liên quan
"Bỏ tăng cường sim2real" (đề cương 5.8), kiểm chứng RQ2.
