# Khối B · Mạng học được

Khối duy nhất có tham số học (ước tính 1–3 triệu tham số). Biến ECG `12 × T` thành tham số điện sinh lý `(a, r, s)` cho 576 nút.

| Module | Thư mục | Vào → Ra |
|---|---|---|
| M2 · Bộ mã hoá ECG | `m2_encoder/` | `12×T` → `Z ∈ ℝ^{L×d}` |
| M3 · Cầu nối ECG → nút | `m3_bridge/` | `Z` + `E` → `F ∈ ℝ^{N×d}` |
| M4 · Giải mã đồ thị | `m4_graph_decoder/` | `F` → `F'` |
| M5 · Đầu tham số | `m5_param_head/` | `F'` → `(a, r, s) ∈ ℝ^{N×3}` |

Ký hiệu: T = 600, N = 576, d = 128. Đề cương mục 5.3. Cấu hình: `configs/model/epgnet.yaml`. Kiểm thử: `tests/block_b/`.

Mô hình ghép (M2–M9) dự kiến đặt tại `src/epgnet/epgnet.py`.
