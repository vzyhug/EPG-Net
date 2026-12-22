# Nguồn dữ liệu

| Bộ | Nguồn | Giấy phép | Thư mục | Trạng thái |
|---|---|---|---|---|
| PTB-XL | PhysioNet | CC BY 4.0 | `data/raw/ptbxl/` | ☐ chưa tải |
| PTB Diagnostic ECG DB | PhysioNet | Ghi trên trang dữ liệu | `data/raw/ptbdb/` | ☐ chưa tải |
| PhysioNet/CinC Challenge 2007 | PhysioNet | Ghi trên trang dữ liệu | `data/raw/physionet2007/` | ☐ chưa tải |
| MIT-BIH Noise Stress Test DB | PhysioNet | Ghi trên trang dữ liệu | `data/raw/nstdb/` | ☑ 1.0.0, 22/12/2026, chỉ bw/em/ma (6 MB), ODC-BY 1.0 |
| ECGsim (phần mềm + dữ liệu mô hình) | ecgsim.org | GNU GPLv3 | `data/raw/ecgsim/` | ☑ 3.0.1, tải 18/12/2026, ca 257 nút (2,9 MB) và 1500 nút (163 MB) |

Khi tải mỗi bộ, ghi lại: phiên bản, ngày tải, dung lượng, và giấy phép chính xác.

## Việc cần xác minh ở tuần 1–2
- [x] ECGsim: file `.ECGsimcase` (nhị phân, định dạng ghi trong `mesh/load_ecgsim.py`); 257 hoặc 1500 nút, không có 576 (QĐ-001).
- [ ] PhysioNet 2007: cấu trúc BSPM, vị trí điện cực, hình học tim–thân, định dạng nhãn 17 đoạn.
- [ ] PTB-XL: danh sách mã SCP cho MI và phân bố likelihood.
