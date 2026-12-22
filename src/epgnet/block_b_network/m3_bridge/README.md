# M3 · Cầu nối ECG → nút (cross-attention)

**Vào:** `Z` `(B, L, d)` + nhúng nút `E` `(N, d)`. **Ra:** `F` `(B, N, d)`.

## Thành phần
- **Nhúng nút:** toạ độ 3D + ID phân đoạn 17 đoạn + k vector riêng Laplacian của lưới (lấy từ `block_c_physics/mesh/`).
- **Cross-attention:** Q = nhúng nút, K/V = token ECG. Mỗi nút "hỏi" ECG phần nào liên quan đến mình.
- Bản đồ attention nút–lead–thời gian được lưu lại để trực quan hoá.

Thay cho bước "feature expansion" bằng tích chập của FGIN.

## Ablation liên quan
"Thay M3 bằng MLP mở rộng" (đề cương 5.8).

## File dự kiến
`node_embedding.py`, `cross_attention.py`.
