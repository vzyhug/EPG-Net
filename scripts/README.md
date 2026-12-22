# Scripts (điểm chạy dòng lệnh)

| Script dự kiến | Việc | Khối |
|---|---|---|
| `download_data` | Tải các bộ PhysioNet vào `data/raw/` | A |
| `build_mesh` | Dựng `data/shared/mesh.npz`, `H.npy` | C |
| `plot_sim_check` | Vẽ hình kiểm tra M0 vào `reports/figures/` | A (M0) |
| `compare_ecgsim` | So M0 với ca xuất từ ECGsim | A (M0) |
| `simulate` | Sinh `data/processed/sim/`, ECG theo cả ba cách tạo sẹo | A (M0) |
| `check_dataset` | Kiểm tra bộ vừa sinh, in bảng ST và QRS theo từng cách | A (M0) |
| `preprocess_real` | Sinh `data/processed/real.h5` | A (M1) |
| `train` | Chạy giai đoạn theo `configs/train/*.yaml` | B, D |
| `run_baselines` | Chạy `configs/experiments/baselines.yaml` | — |
| `run_ablation` | Chạy `configs/experiments/ablation.yaml` | — |
| `evaluate` | Tính chỉ số, xuất bảng và hình vào `reports/` | D |
