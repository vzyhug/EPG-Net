# Khối C · Lõi vật lý khả vi (không có tham số học)

Công thức điện sinh lý cố định, cài bằng PyTorch để lan truyền gradient. **Dùng chung** cho M0 (sinh dữ liệu) và trong mạng, nên dữ liệu và mô hình dùng đúng một mô hình điện sinh lý.

| Module | Thư mục | Vai trò |
|---|---|---|
| Lưới thất | `mesh/` | Hình học, đồ thị, nhãn 17 đoạn, Laplacian |
| M6 · Bộ sinh TMP | `m6_tmp_generator/` | `û = g(a, r, s)` |
| M7 · Lớp thuận | `m7_forward/` | `ŷ = H·û` |

Đề cương mục 5.2 (M0, bước 1 và 4) và 5.4. Kiểm thử: `tests/block_c/`.

**Nên làm khối này đầu tiên.** Nếu lấy được `H` và M6 sinh ECG giống ECGsim thì rủi ro lớn nhất của đề tài coi như đã giải quyết.
