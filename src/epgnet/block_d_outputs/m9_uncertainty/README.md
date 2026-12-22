# M9 · Ước lượng độ bất định

**Ra:** trung bình và phương sai của `s` trên lưới, độ tin cậy theo đoạn.

| Phương án | Khi nào dùng | Chi phí |
|---|---|---|
| Deep ensemble 3 mô hình (3 seed) | Có GPU | ×3 thời gian huấn luyện |
| MC-dropout (1 mô hình, nhiều lượt suy luận) | Chỉ có CPU | ×1 huấn luyện |

## Đánh giá
Expected Calibration Error (ECE), tương quan giữa độ bất định và sai số.

**Cấu hình:** `configs/train/ensemble.yaml`.

## File dự kiến
`ensemble.py`, `mc_dropout.py`, `calibration.py`.
