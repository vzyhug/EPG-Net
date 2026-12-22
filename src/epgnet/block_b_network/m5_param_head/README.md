# M5 · Đầu tham số điện sinh lý

**Vào:** `F'` `(B, N, d)`. **Ra:** `(a, r, s)` `(B, N, 3)`.

| Tham số | Ý nghĩa | Kích hoạt |
|---|---|---|
| `a_i` | Thời điểm khử cực (ms) | softplus |
| `r_i` | Thời điểm tái cực (ms) | `r = a + softplus(·)` để luôn có `r > a` |
| `s_i` | Mức sẹo, 0 = lành, 1 = sẹo hoàn toàn | sigmoid |

Chỉ 3 × 576 giá trị thay vì 576 × T giá trị TMP. Đây là trung tâm của RQ1.

## Ablation liên quan
"Bỏ tham số hoá: dự đoán TMP trực tiếp" (đề cương 5.8). Đây là baseline chính để trả lời RQ1.

## File dự kiến
`param_head.py`.
