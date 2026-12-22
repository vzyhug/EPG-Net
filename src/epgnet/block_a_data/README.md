# Khối A · Dữ liệu (không có tham số học)

Biến hai nguồn dữ liệu (ECG mô phỏng có nhãn đầy đủ, ECG thực công khai gần như không nhãn) thành **một định dạng chung** cho khối B. Toàn bộ khối chạy trên CPU.

| Module | Thư mục | Đề cương |
|---|---|---|
| M0 · Mô phỏng | `m0_simulation/` | 5.2 – M0 |
| Tăng cường (A2) | `augmentation/` | 5.2 – A2 |
| M1 · Tiền xử lý chung | `m1_preprocessing/` | 5.2 – M1 |
| Kho dữ liệu, nhãn, dataloader | `datasets/` | 4, 5.2 – Lưu trữ |

**Luồng:** `M0 → A2 → M1 → data/processed/sim/` và `ECG thực → kiểm tra chất lượng → M1 → datasets/real.h5`.

**Phụ thuộc:** M0 dùng lại `block_c_physics/` (lưới, M6, M7) để dữ liệu và mạng chung một mô hình điện sinh lý.

**Cấu hình:** `configs/data/*.yaml`. **Kiểm thử:** `tests/block_a/`.
