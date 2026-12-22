# Lưới thất (dùng chung)

**Ra:** `data/shared/mesh.npz` gồm `verts (N,3)`, `faces`, `seg_id (N,)` (17 đoạn AHA), `is_endo (N,)`, danh sách cạnh tiếp tuyến và cạnh xuyên thành, k vector riêng Laplacian.

## Nguồn hình học (theo thứ tự ưu tiên)
1. File dữ liệu đi kèm ECGsim (`data/raw/ecgsim/`). Cần xác minh định dạng ở tuần 1–2.
2. Hình học tim–thân của PhysioNet 2007 (`data/raw/physionet2007/`).

## Gán nhãn 17 đoạn cho từng nút
Theo trục dài thất trái: chia đáy / giữa / mỏm / đỉnh mỏm, rồi chia góc quanh trục theo AHA 2002. Kiểm tra bằng bull's-eye.

## File dự kiến
`load_ecgsim.py`, `load_pn2007.py`, `segments.py`, `graph.py` (cạnh, Laplacian).

Ghi quyết định chọn nguồn vào `docs/decisions.md`.
