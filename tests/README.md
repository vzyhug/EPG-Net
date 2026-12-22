# Kiểm thử theo khối

| Thư mục | Kiểm tra chính |
|---|---|
| `block_a/` | Shape đầu ra M0/M1; nhãn 17 đoạn đúng; chia tập không rò rỉ theo nút gốc / bệnh nhân |
| `block_b/` | Shape qua M2→M5; ràng buộc `r > a`, `s ∈ [0, 1]` |
| `block_c/` | Tổng hàng `A` ≈ 0; gradcheck của M6; ECG từ M7 khớp ECGsim (r ≥ 0,98) |
| `block_d/` | Gộp 17 đoạn; mỗi loss bằng 0 khi dự đoán trùng ground truth |
