# M6 · Bộ sinh TMP khả vi

**Vào:** `(a, r, s)` `(B, N, 3)`. **Ra:** `û` `(B, N, T)` (mV).

## Công thức
```
û_i(t) = (1 − s_i) · [V_rest + A · σ(β_d (t − a_i)) · (1 − σ(β_r (t − r_i)))] + s_i · V_rest
```
V_rest = −85 mV, A = 100 mV, β_d lớn (khử cực dốc ~2 ms), β_r nhỏ hơn (tái cực thoải), lấy mẫu 1 kHz, T = 600.

Cùng một hàm này được M0 gọi khi sinh dữ liệu, nên không cần lưu TMP vào HDF5.

## Tiêu chí hoàn thành
- [ ] Gradient theo `a`, `r`, `s` khác 0 và ổn định (kiểm tra bằng `torch.autograd.gradcheck`).
- [ ] Hình dạng TMP khớp với TMP mẫu của ECGsim.

**Cấu hình:** khối `tmp` trong `configs/data/simulation.yaml`.

## File dự kiến
`tmp_generator.py`.
