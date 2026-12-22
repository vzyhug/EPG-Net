# M0 · Bộ mô phỏng ECG–TMP

**Mục đích:** sinh 15.000–20.000 cặp (tham số nút, ECG 12 chuyển đạo) có nhãn đầy đủ để huấn luyện có giám sát và đánh giá định lượng.

## Vào / Ra
| | Nội dung | Kích thước |
|---|---|---|
| Vào | Lưới thất + `H` (từ `block_c_physics/`), cấu hình `configs/data/simulation.yaml` | N = 576 nút |
| Ra | `params = (a, r, s)`, `ecg_clean`, nhãn 17 đoạn, vùng mạch, độ xuyên thành, % thất trái bị sẹo | `(n, 576, 3)`, `(n, 12, 600)` |

## Các bước
1. **Trình tự kích hoạt `a`:** Dijkstra đa nguồn trên đồ thị lưới. Cạnh tiếp tuyến 0,7 m/s, cạnh xuyên thành 0,28 m/s, 3–5 điểm khởi phát nội tâm mạc. Nút sẹo bị loại khỏi đồ thị.
2. **Tái cực `r`:** `r_i = a_i + APD_i`, APD trung bình mỗi ca 215–300 ms (đề cương 200–300, xem QĐ-005), gradient đáy–mỏm và nội–thượng tâm mạc.
3. **Kịch bản sẹo `s`:** vùng LAD/LCX/RCA (~15% đa nhánh, ~10% bình thường). Lan từ nút gốc theo khoảng cách địa lý, chiếm 3–40% thất trái. Có loại dưới nội tâm mạc, xuyên thành, và vùng viền `0 < s_i < 1`.
4. **TMP + ECG:** gọi M6 (`û = g(a, r, s)`) rồi M7 (`y = H·û`).
5. **Nhãn:** một đoạn dương tính nếu có ≥ 2 nút bất thường (theo [P2]).
6. **Chia tập 8:1:1 theo nút gốc và vùng**, không chia ngẫu nhiên từng mẫu.

## Kiểm định (tiêu chí hoàn thành)
- [ ] So với ECGsim GUI trên 10–20 cấu hình: Pearson r ≥ 0,98 từng chuyển đạo. Đã xong 1 (nhịp bình thường, r thấp nhất 0,987).
- [ ] ECG bình thường: QRS 80–110 ms (89% số ca), QT 350–450 ms (97% số ca), trục và tiến triển sóng R hợp lý (chưa kiểm tra).
- [ ] So với PTB-XL cùng vùng MI: bảng DTW và t-test biên độ/thời gian sóng Q/R/S/T/ST (như Fig. 4–5 [P1]).
- [ ] Bull's-eye của các vùng gốc hiển thị đúng vị trí.

## Cách chạy
File ca bệnh ECGsim lưu bằng Git LFS: cài Git LFS rồi chạy `git lfs pull` sau khi clone.
```
python scripts/build_mesh.py
python scripts/simulate.py --jobs 2
python scripts/check_dataset.py
python scripts/plot_sim_check.py
python scripts/compare_ecgsim.py
python -m pytest tests
```
Bộ đầy đủ (20.000 ca) ghi ra thư mục `data/processed/sim/`, mỗi trường một file `.npy`. Bộ này không đưa lên Git vì quá nặng, nhưng sinh lại ra đúng kết quả cũ nhờ seed cố định.

Mỗi ca có một bộ `params` và nhãn, cùng ba ECG tương ứng ba cách tạo sẹo (QĐ-003): `ecg_clamped`, `ecg_detour`, `ecg_neighbor`. Đọc bằng `load_dataset("data/processed/sim")`.

`data/interim/sim_pilot.npz` là lô thử 1024 ca trước đó, ECG theo công thức đề cương (`clamped`).

## File
`activation.py` (Dijkstra), `repolarization.py`, `scenarios.py` (sinh sẹo + nhãn), `simulate.py` (vòng lặp sinh dữ liệu), `validate.py` (đã có: so với ECG trong file ECGsim, bảng QRS/ST/biên độ; so với ca xuất từ ECGsim; chưa có: DTW, t-test).

## Ablation liên quan
Không có trực tiếp. Chất lượng mô phỏng quyết định giới hạn trên của mọi kết quả.
