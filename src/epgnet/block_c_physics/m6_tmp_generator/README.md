# M6 · Bộ sinh TMP khả vi

**Vào:** `(a, r, s)` `(B, N, 3)`. **Ra:** `û` `(B, N, T)` (mV).

## Công thức
```
û_i(t) = (1 − s_i) · [V_rest + A · σ(β_d (t − a_i)) · (1 − σ(β_r (t − r_i)))] + s_i · V_rest
```
V_rest = −85 mV, A = 100 mV, β_d lớn (khử cực dốc ~2 ms), β_r nhỏ hơn (tái cực thoải), lấy mẫu 1 kHz, T = 600.

Đó là cách `clamped`, theo đề cương và là mặc định. `tmp.scar_source` chọn một trong ba cách (QĐ-003):

| Giá trị | Công thức |
|---|---|
| `clamped` (cách chính) | `û = (1 − s)·u + s·V_rest` |
| `detour` | `û = u`, sẹo chỉ tác động qua a, r |
| `neighbor` | `û = (1 − s)·u + s·W·û`, giải hệ tuyến tính trên các nút có s > 0 |

Cùng một hàm này được M0 gọi khi sinh dữ liệu, nên không cần lưu TMP vào bộ dữ liệu.

## Tiêu chí hoàn thành
- [x] Gradient theo `a`, `r`, `s` khác 0 và ổn định (kiểm tra bằng `torch.autograd.gradcheck`).
- [ ] Hình dạng TMP khớp với TMP mẫu của ECGsim.

**Cấu hình:** khối `tmp` trong `configs/data/simulation.yaml`.

## File dự kiến
`tmp_generator.py`.
