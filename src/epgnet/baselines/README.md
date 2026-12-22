# Phương pháp so sánh (đề cương 5.7)

| Nhóm | Phương pháp | Thư mục | Kiểm chứng |
|---|---|---|---|
| Cổ điển (cùng `H`) | Tikhonov bậc 0/2, Total Variation, ISTA/FISTA | `classical/` | Mức sàn của bài toán ngược |
| Học sâu | CNN/ResNet-1D phân loại 17 đoạn trực tiếp | `deep/` | Có cần tái tạo không gian không |
| Học sâu | Mạng dự đoán TMP trực tiếp 576×T, cùng backbone M2–M4 | `deep/` | **RQ1** |
| Học sâu | Tái hiện rút gọn FGIN theo mô tả [P1] | `deep/` | So với trạng thái hiện tại |
| Văn bản | Kết quả công bố trên PhysioNet 2007 (Bảng IV [P1]) | — | So sánh ngoài |

Cấu hình: `configs/experiments/baselines.yaml`.
