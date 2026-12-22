# M8 · Đầu phân đoạn 17 đoạn

**Vào:** `s` `(B, N)` + `seg_id` từ `block_c_physics/mesh/`. **Ra:** xác suất sẹo `(B, 17)`, vùng mạch `(B, 3)`, độ xuyên thành theo đoạn `(B, 17)`.

## Thành phần
- Gộp mean hoặc attention pooling theo nhãn đoạn của từng nút.
- Vùng mạch suy ra theo AHA 2002: LAD ≈ {1, 2, 7, 8, 13, 14, 17}, RCA ≈ {3, 4, 9, 10, 15}, LCX ≈ {5, 6, 11, 12, 16}.
- Độ xuyên thành: so `s` của nút nội tâm mạc và thượng tâm mạc trong cùng đoạn.

## File dự kiến
`segment_pooling.py`, `territory.py`.
