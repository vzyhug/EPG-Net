# Đánh giá và trực quan hoá (đề cương 5.9)

| Mức | Chỉ số |
|---|---|
| Tái tạo (mô phỏng) | Pearson r, RMSE, SSIM của TMP; MAE thời điểm kích hoạt; Dice vùng sẹo trên lưới |
| Định vị theo đoạn | Accuracy, Sensitivity, Specificity, PPV, NPV, F1, AUC; Segment Overlap (SO); Centroid Estimates Distance (CED) |
| Theo vùng mạch | Accuracy, F1, AUC cho LAD/LCX/RCA và SVT/DVT/TVT |
| Độ bền | Hiệu năng theo SNR và theo mức trộn lead |
| Độ bất định | ECE, tương quan bất định – sai số |
| Thống kê | Khoảng tin cậy 95% bằng bootstrap; Wilcoxon signed-rank cho so sánh cặp |

Báo cáo hiệu năng trên **toàn bộ** mẫu kiểm định, kể cả ca thất bại.

**Kết quả** ghi vào `reports/tables/`, **hình** vào `reports/figures/`.

## File dự kiến
`metrics_reconstruction.py`, `metrics_localization.py`, `statistics.py`, `bullseye.py`, `viz3d.py` (pyvista/plotly), `attention_maps.py`.
