"""So M0 với các ca xuất từ giao diện ECGsim. Không có tham số: chạy mọi thư mục trong data/raw/ecgsim/validation.

Ví dụ một ca: python scripts/compare_ecgsim.py data/raw/ecgsim/validation/01_normal/normal_young_male
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from epgnet.block_a_data.m0_simulation.simulate import Simulator
from epgnet.block_a_data.m0_simulation.validate import compare_ecgsim_export
from epgnet.block_c_physics.m7_forward.leads import LEADS
from epgnet.block_c_physics.mesh import build
from epgnet.config import resolve

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    folders = [resolve(a) for a in sys.argv[1:]] or sorted(
        p.parents[1] for p in resolve("data/raw/ecgsim/validation").glob("*/*/ecgs/standard_12.adaptECG"))
    cfg, _ = build.default_configs()
    sim = Simulator(*build.load(cfg), cfg)
    passed = 0
    for folder in folders:
        out = compare_ecgsim_export(sim, folder)
        ok = out["r"].min() >= 0.98
        passed += ok
        worst = LEADS[int(out["r"].argmin())]
        print(f"\n{Path(folder).parent.name}: {'đạt' if ok else 'KHÔNG ĐẠT'} (r thấp nhất {out['r'].min():.4f} ở {worst})")
        print(f"  Nút có s ≥ 0,5: {out['n_scar']}, khử cực kéo dài {out['qrs_ms']:.0f} ms, "
              f"H lệch {out['h_max_diff']:.0e}, TMP lệch RMSE {out['tmp_rmse_mv']:.1f} mV")
        print("  r theo chuyển đạo: " + "  ".join(f"{k} {r:.3f}" for k, r in zip(LEADS, out["r"])))
        g = out["stt_gain"]
        print(f"  ECG ECGsim xuất / (nguồn × H của chính ECGsim), đoạn ST-T: {g.min():.3f}–{g.max():.3f}")
    print(f"\n{passed}/{len(folders)} ca đạt tiêu chí r ≥ 0,98 ở cả 12 chuyển đạo")
