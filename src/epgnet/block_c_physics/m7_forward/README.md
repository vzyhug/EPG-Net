# M7 · Lớp thuận vật lý

**Vào:** `û` `(B, N, T)`. **Ra:** `ŷ = g · H · û` `(B, 12, T)`, với `g` là hệ số khuếch đại toàn cục (ước lượng theo từng bản ghi khi áp cho ECG thực).

## Dựng ma trận `H` (12 × 576, cố định)
- 9 điện cực → 12 chuyển đạo bằng ma trận tổ hợp `L` (12 × 9), tham chiếu Wilson's Central Terminal: `H = L · A[điện cực, :]`.
- **Phương án 1:** `A` lấy từ ma trận chuyển trong dữ liệu ECGsim.
- **Phương án 2 (dự phòng, không cần BEM):** EDL trong môi trường đồng nhất vô hạn bằng góc khối,
  `Φ(x, t) ≈ −(1/4π) · Σ_n Ω_n(x) · V_n(t)`, với `Ω_n(x)` tính bằng công thức van Oosterom–Strackee (1983).

## Tiêu chí hoàn thành
- [x] Tổng mỗi hàng của `A` ≈ 0 (cộng hằng số vào mọi TMP không làm đổi ECG).
- [x] Một TMP thử cho ECG giống ECGsim: Pearson r ≥ 0,98.

**Ra file:** `data/shared/H.npy`, `data/shared/A_full.npy`.

## File dự kiến
`leads.py` (ma trận `L`), `transfer_ecgsim.py`, `solid_angle.py`, `forward.py`.
