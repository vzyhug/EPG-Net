# M1 · Tiền xử lý chung

**Mục đích:** đưa ECG thực và ECG mô phỏng đã tăng cường về cùng định dạng `12 × 600` (1 kHz, một chu kỳ QRST căn theo QRS onset).

## Chuỗi bước
| # | Bước | Tham số |
|---|---|---|
| 0 | Kiểm tra chất lượng (chỉ ECG thực) | Loại lead phẳng (SD < 0,01 mV), bão hoà, đảo dây chi, < 3 nhịp hợp lệ |
| 1 | Resample | 1 kHz |
| 2 | Khử trôi nền | Butterworth high-pass bậc 5, 1 Hz, zero-phase |
| 3 | Notch (tuỳ chọn) | 50 Hz |
| 4 | Low-pass | 80–100 Hz |
| 5 | Khử nhiễu SWT | 6 mức, soft threshold `σ√(2 ln N)`, σ = MAD/0,6745 |
| 6 | Phát hiện R | Pan-Tompkins / `neurokit2` trên tổ hợp II + V2 + V5 |
| 7 | Median beat | Loại nhịp có tương quan < 0,9 với khuôn mẫu |
| 8 | Căn thời gian | QRS onset tại t ≈ 10 ms, cắt/pad về T = 600 |
| 9 | Đường đẳng điện | Trừ mức đoạn PR |
| 10 | Hai bản đầu ra | `ecg_mV` (cho `L_fwd`) và `ecg_norm` (đầu vào mạng) |

**Lưu ý:** không chuẩn hoá z-score riêng từng lead trước khi tính `L_fwd`, vì làm vậy phá quan hệ biên độ giữa các chuyển đạo mà `H` cần.

## Tiêu chí hoàn thành
- [ ] ≥ 95% bản ghi PTB-XL qua được kiểm tra chất lượng.
- [ ] Median beat căn đúng QRS onset (kiểm tra trực quan ngẫu nhiên 50 bản ghi).
- [ ] Chạy song song bằng `joblib`, có cache tại `data/interim/`.

**Cấu hình:** `configs/data/preprocessing.yaml`.

## File dự kiến
`quality.py`, `filters.py`, `wavelet_denoise.py`, `beats.py` (R-peak, median beat, căn thời gian), `pipeline.py`.
