# M4 · Bộ giải mã đồ thị trên lưới thất

**Vào:** `F` `(B, N, d)` + đồ thị lưới (cạnh từ `block_c_physics/mesh/`). **Ra:** `F'` `(B, N, d)`.

## Thành phần
3–4 lớp GAT (hoặc ChebConv) trên lưới tam giác, có residual và LayerNorm. Thư viện: PyTorch Geometric.

## Ablation liên quan
"Bỏ GAT" (đề cương 5.8).

## File dự kiến
`graph_decoder.py`.
