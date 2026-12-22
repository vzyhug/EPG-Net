# EPG-Net · Electrophysiology-Guided Deep Learning for MI Localization from 12-Lead ECG

Khoá luận tốt nghiệp (CNTT – KHDL): *Nghiên cứu mô hình học sâu có ràng buộc điện sinh lý nhằm định vị và tái tạo bản đồ tổn thương cơ tim từ tín hiệu điện tâm đồ 12 chuyển đạo.*

Nghiên cứu phương pháp tính toán (in-silico): chỉ dùng laptop, dữ liệu công khai (PhysioNet) và phần mềm miễn phí. Đề cương đầy đủ: [de-cuong-nghien-cuu.md](de-cuong-nghien-cuu.md) (bản Word: `de-cuong-nghien-cuu-v2.docx`).

## Kiến trúc: 4 khối, 10 module

| Khối | Module | Thư mục | Học? | Đề cương |
|---|---|---|---|---|
| **A · Dữ liệu** | M0 Mô phỏng | `src/epgnet/block_a_data/m0_simulation/` | Không | 5.2 |
| | A2 Tăng cường | `src/epgnet/block_a_data/augmentation/` | Không | 5.2 |
| | M1 Tiền xử lý | `src/epgnet/block_a_data/m1_preprocessing/` | Không | 5.2 |
| | Kho dữ liệu, nhãn | `src/epgnet/block_a_data/datasets/` | Không | 4 |
| **B · Mạng học được** | M2 Bộ mã hoá ECG | `src/epgnet/block_b_network/m2_encoder/` | Có | 5.3 |
| | M3 Cầu nối ECG → nút | `src/epgnet/block_b_network/m3_bridge/` | Có | 5.3 |
| | M4 Giải mã đồ thị | `src/epgnet/block_b_network/m4_graph_decoder/` | Có | 5.3 |
| | M5 Đầu tham số | `src/epgnet/block_b_network/m5_param_head/` | Có | 5.3 |
| **C · Lõi vật lý** | Lưới thất | `src/epgnet/block_c_physics/mesh/` | Không | 5.2 |
| | M6 Bộ sinh TMP | `src/epgnet/block_c_physics/m6_tmp_generator/` | Không | 5.4 |
| | M7 Lớp thuận H | `src/epgnet/block_c_physics/m7_forward/` | Không | 5.4 |
| **D · Đầu ra & loss** | M8 Phân đoạn | `src/epgnet/block_d_outputs/m8_segment_head/` | Không | 5.5 |
| | M9 Bất định | `src/epgnet/block_d_outputs/m9_uncertainty/` | — | 5.5 |
| | Hàm mất mát | `src/epgnet/block_d_outputs/losses/` | — | 5.5 |

Ngoài 4 khối: `baselines/` (5.7), `training/` (5.6), `evaluation/` (5.9).

## Cây thư mục
```
KLKS/
├── de-cuong-nghien-cuu.md        đề cương (nguồn chính)
├── docs/                         kiến trúc, dữ liệu, quyết định, nhật ký, đóng góp
├── configs/                      cấu hình YAML theo khối
│   ├── data/                     simulation, augmentation, preprocessing, datasets
│   ├── model/                    epgnet
│   ├── train/                    stage1, stage2, ensemble
│   ├── eval/                     metrics
│   └── experiments/              ablation, baselines
├── data/                         (ECGsim, mesh, H, lô thử; file lớn dùng Git LFS)
│   ├── raw/                      ptbxl, ptbdb, physionet2007, nstdb, ecgsim
│   ├── interim/                  cache tiền xử lý
│   ├── processed/                sim/ (sinh lại bằng scripts/simulate.py), real.h5
│   └── shared/                   H.npy, A_full.npy, mesh.npz
├── src/epgnet/
│   ├── block_a_data/             M0, A2, M1, datasets
│   ├── block_b_network/          M2, M3, M4, M5
│   ├── block_c_physics/          mesh, M6, M7
│   ├── block_d_outputs/          M8, M9, losses
│   ├── baselines/                classical, deep
│   ├── training/
│   └── evaluation/
├── experiments/runs/             kết quả từng lần chạy
├── notebooks/                    khám phá, kiểm tra trực quan
├── scripts/                      điểm chạy dòng lệnh
├── tests/                        block_a … block_d
└── reports/                      figures, tables, thesis
```

## Thứ tự triển khai (theo kế hoạch 16 tuần, đề cương mục 7)
1. **Tuần 1–2:** tải dữ liệu vào `data/raw/`; xác minh hình học/ma trận của ECGsim và PhysioNet 2007; ghi quyết định vào `docs/decisions.md`.
2. **Tuần 3–5:** khối C (`mesh`, M7, M6), rồi M0.
3. **Tuần 6:** M1, `datasets/`.
4. **Tuần 7–8:** `baselines/`.
5. **Tuần 9–12:** khối B + D, `training/` giai đoạn 1 → 2 → ensemble.
6. **Tuần 13:** ablation (`configs/experiments/ablation.yaml`).
7. **Tuần 14–16:** `reports/`, luận văn, demo.

## Môi trường
Python 3.12 (`.venv`), thư viện trong `requirements.txt`. Khuyến nghị RAM 16 GB, SSD trống ~30 GB; GPU NVIDIA là lợi thế nhưng không bắt buộc.
