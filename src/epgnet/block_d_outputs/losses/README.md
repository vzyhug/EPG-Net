# Hàm mất mát điện sinh lý

```
L = L_sup + λ_f·L_fwd + λ_e·L_eik + λ_g·L_graph + λ_s·L_seg
```

| Thành phần | Công thức (khái quát) | Áp dụng cho | Ý nghĩa |
|---|---|---|---|
| `L_sup` | Huber(û, u) + BCE/Dice(s, s^GT) + L1(a, a^GT) | Chỉ mô phỏng | Giám sát trực tiếp |
| `L_fwd` | Pseudo-Huber(g·H·û − y) | Mô phỏng (y sạch) + ECG thực (`ecg_mV`) | Nhất quán vật lý |
| `L_eik` | Σ_i ( ‖∇a_i‖·v_i − 1 )² trên lưới | Mọi mẫu | Kích hoạt lan truyền hợp lý |
| `L_graph` | Σ_(i,j) w_ij·(1 − abs(s_i − s_j))·‖a_i − a_j‖² | Mọi mẫu | Làm trơn nhưng không nhoè biên sẹo |
| `L_seg` | BCE đa nhãn 17 đoạn | Mô phỏng (+ nhãn vùng yếu PTB-XL, có mask) | Tối ưu mục tiêu lâm sàng |

Trọng số λ đặt trong `configs/train/stage1.yaml` và `stage2.yaml`. Phân tích độ nhạy λ theo lưới (như Fig. 11 [P1]).

## Ablation liên quan
Bỏ lần lượt `L_fwd`, `L_eik`, `L_graph` (đề cương 5.8).

## File dự kiến
`supervised.py`, `physics.py` (`L_fwd`, `L_eik`, `L_graph`), `segment.py`, `total.py`.
