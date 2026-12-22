# Khối D · Đầu ra và hàm mất mát

| Module | Thư mục | Vai trò |
|---|---|---|
| M8 · Phân đoạn | `m8_segment_head/` | Gộp `s_i` theo 17 đoạn → vùng LAD/LCX/RCA |
| M9 · Bất định | `m9_uncertainty/` | Ensemble 3 mô hình hoặc MC-dropout |
| Hàm mất mát | `losses/` | `L_sup`, `L_fwd`, `L_eik`, `L_graph`, `L_seg` |

**Đầu ra cuối:** bull's-eye 17 đoạn, bản đồ sẹo 3D, độ xuyên thành theo đoạn, bản đồ bất định.

Đề cương mục 5.5. Kiểm thử: `tests/block_d/`.
