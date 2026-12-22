# Kiến trúc EPG-Net

Nguồn chính: đề cương mục 5.1. File này chỉ ghi phần thay đổi so với đề cương và các giao diện (interface) giữa các module.

## Giao diện giữa các module
| Từ → Đến | Dữ liệu | Kích thước |
|---|---|---|
| M1 → M2 | `ecg_norm` | `(B, 12, 600)` |
| M1 → losses | `ecg_mV` | `(B, 12, 600)` |
| M2 → M3 | token `Z` | `(B, L, 128)` |
| mesh → M3 | nhúng nút `E` | `(576, 128)` |
| M3 → M4 | `F` | `(B, 576, 128)` |
| mesh → M4 | cạnh lưới | `(2, n_edges)` |
| M4 → M5 | `F'` | `(B, 576, 128)` |
| M5 → M6, M8, losses | `(a, r, s)` | `(B, 576, 3)` |
| M6 → M7, losses | `û` | `(B, 576, 600)` |
| M7 → losses | `ŷ` | `(B, 12, 600)` |
| M8 → đầu ra, losses | xác suất 17 đoạn, vùng mạch | `(B, 17)`, `(B, 3)` |

## Nguyên tắc
- Khối C dùng chung cho M0 và trong mạng: không được có hai bản cài đặt công thức TMP.
- Mọi siêu tham số nằm trong `configs/`, không đặt cứng trong mã.
- Mỗi ablation là một cờ trong `configs/model/epgnet.yaml` hoặc trọng số loss, không tách nhánh mã.

## Thay đổi so với đề cương
- N = 1500 nút (lưới ECGsim), không phải 576. Mọi kích thước 576 trong tài liệu đọc là N (QĐ-001).
- Trình tự khử cực, nguồn điện của sẹo và quy ước nhãn: QĐ-002 đến QĐ-004.
