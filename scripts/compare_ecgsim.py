"""So M0 với ca xuất từ giao diện ECGsim. Ví dụ: python scripts/compare_ecgsim.py [thư mục ca]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from epgnet.block_a_data.m0_simulation.simulate import Simulator  # noqa: E402
from epgnet.block_a_data.m0_simulation.validate import compare_ecgsim_export  # noqa: E402
from epgnet.block_c_physics.m7_forward.leads import LEADS  # noqa: E402
from epgnet.block_c_physics.mesh import build  # noqa: E402
from epgnet.config import resolve  # noqa: E402

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    folder = resolve(sys.argv[1] if len(sys.argv) > 1 else
                     "data/raw/ecgsim/validation/01_normal/normal_young_male")
    cfg, _ = build.default_configs()
    out = compare_ecgsim_export(Simulator(*build.load(cfg), cfg), folder)
    print(f"H lệch nhiều nhất {out['h_max_diff']:.1e}, TMP lệch RMSE {out['tmp_rmse_mv']:.1f} mV")
    for lead, r, k in zip(LEADS, out["r"], out["amplitude_ratio"]):
        print(f"{lead:4s} r = {r:.4f}   biên độ dự án / ECGsim = {k:.2f}   {'đạt' if r >= 0.98 else 'KHÔNG ĐẠT'}")
    g = out["stt_gain"]
    print(f"\nNguồn × H của chính ECGsim, so ở đoạn ST-T:"
          f"\n  ECG mô phỏng ECGsim xuất ra = {g.min():.3f}–{g.max():.3f} lần"
          f"\n  ECG đo thật kèm ca bệnh (cả nhịp) = {out['measured_gain']:.3f} lần")
