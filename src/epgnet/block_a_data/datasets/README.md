# Kho dữ liệu, nhãn và dataloader

## Nguồn dữ liệu (tải về `data/raw/`)
| Bộ | Thư mục | Vai trò |
|---|---|---|
| PTB-XL (500 Hz) | `data/raw/ptbxl/` | Tự giám sát (không nhãn) + nhãn yếu theo vùng |
| PTB Diagnostic | `data/raw/ptbdb/` | Nhãn yếu thứ hai |
| PhysioNet 2007 | `data/raw/physionet2007/` | Kiểm định ngoài (nhãn 17 đoạn từ MRI) + hình học dự phòng |
| MIT-BIH NSTDB | `data/raw/nstdb/` | Nhiễu thực cho A2 |
| ECGsim | `data/raw/ecgsim/` | Lưới, lồng ngực, ma trận chuyển |

## Ánh xạ nhãn PTB-XL → vùng mạch
`scp_codes` có likelihood ≥ 50: AMI, ASMI, ALMI → LAD · IMI → RCA · ILMI, IPLMI → RCA + LCX · LMI, PMI → LCX. Nhãn mơ hồ: mask `-1` ("không chắc"), không tính loss. Chia tập theo `strat_fold` (fold 9: val, fold 10: test), theo bệnh nhân.

## Lược đồ dữ liệu
```
data/processed/sim/     ecg_clamped, ecg_detour, ecg_neighbor (n,12,600) f32: ba cách tạo sẹo, QĐ-003
                        params (n,1500,3) f16 [a, r, s], dùng chung cho cả ba
                        seg17 (n,17) u8   territory (n,3) u8   transmural (n,17)
                        scenario_id, seed_node, kind, split, lv_fraction, v_scale, apd_mean
                        (mỗi trường một file .npy, đọc bằng load_dataset trong m0_simulation/simulate.py)
data/processed/real.h5  /ecg_mV (n,12,600) f32   /quality (n,) u8   /territory (n,3) i8
                        /meta: source, record_id, patient_id, n_beats, qrs_onset, split
data/shared/            H.npy (12,1500)   A_full.npy   mesh.npz
```
Không lưu TMP: dựng lại bằng M6 khi huấn luyện (≈ 70 MB tham số thay vì ≈ 10 GB TMP).

**Cấu hình:** `configs/data/datasets.yaml`.

## File dự kiến
`download.py` (dùng `wfdb`), `labels.py`, `h5_store.py`, `sim_dataset.py`, `real_dataset.py`.
