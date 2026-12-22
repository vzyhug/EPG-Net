# Baseline cổ điển

Giải `min_u ‖H·u − y‖² + λ·R(u)` với cùng `H` của M7.
- Tikhonov bậc 0 (R = ‖u‖²) và bậc 2 (R = ‖Δu‖², Laplacian lưới).
- Total Variation trên đồ thị lưới.
- ISTA / FISTA với chuẩn L1.

Chọn λ bằng L-curve hoặc trên tập val. Ngưỡng hoá TMP để suy ra vùng sẹo, rồi gộp 17 đoạn như M8.

## File dự kiến
`tikhonov.py`, `total_variation.py`, `fista.py`.
