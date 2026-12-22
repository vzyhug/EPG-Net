# M2 · Bộ mã hoá ECG thời gian – tần số

**Vào:** `ecg_norm` `(B, 12, T)`. **Ra:** token `Z` `(B, L, d)`.

## Thành phần
- **Nhánh thời gian:** Conv1D chia patch 20 ms, rồi Transformer theo lead và thời gian.
- **Nhánh tần số:** DWT 4 mức, xếp chồng các dải tần làm kênh.
- Hợp nhất hai nhánh bằng attention.

Kế thừa trực giác "frequency-enhanced" của FGIN [P1] nhưng gọn hơn.

## Ablation liên quan
"Bỏ nhánh tần số" (đề cương 5.8).

## File dự kiến
`temporal.py`, `spectral.py`, `encoder.py`.
