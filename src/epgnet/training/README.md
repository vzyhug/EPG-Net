# Huấn luyện (đề cương 5.6)

| Giai đoạn | Dữ liệu | Module cập nhật | Loss | Cấu hình |
|---|---|---|---|---|
| 1. Có giám sát | Mô phỏng + tăng cường | M2–M5 | Tất cả | `configs/train/stage1.yaml` |
| 2. Tự giám sát | PTB-XL không nhãn + ~30% batch mô phỏng | M2–M5 (có thể đóng băng M4) | `L_fwd + L_eik + L_graph` (+ `L_sup` cho batch mô phỏng) | `configs/train/stage2.yaml` |
| 3. Ensemble | Lặp 1–2 với 3 seed | — | — | `configs/train/ensemble.yaml` |

Mỗi lần chạy ghi vào `experiments/runs/<ngày>_<tên>/`: cấu hình đã dùng, checkpoint, log TensorBoard/MLflow, kết quả đánh giá.

Mẹo cho laptop: mixed precision; hạ 500 Hz (T = 300) nếu chỉ có CPU; curriculum từ sẹo lớn đến sẹo nhỏ.

## File dự kiến
`stage1.py`, `stage2.py`, `ensemble.py`, `trainer.py`, `callbacks.py`.
