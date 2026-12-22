"""So ba cách tạo sẹo (QĐ-003) trên mọi ca có sẹo của bộ mô phỏng: độ lệch ST và mức ECG đổi so với chính quả tim đó khi không có sẹo."""
import argparse
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
import torch

from epgnet.block_a_data.m0_simulation.scenarios import KINDS
from epgnet.block_a_data.m0_simulation.simulate import Simulator, load_dataset
from epgnet.block_c_physics.m6_tmp_generator.tmp_generator import SCAR_SOURCES
from epgnet.block_c_physics.mesh import build


def measure(folder, rows):
    """(số ca, cách, 3): |ST| lớn nhất, ECG đổi lớn nhất, biên độ đỉnh–đỉnh lớn nhất trong 12 chuyển đạo (mV)."""
    torch.set_num_threads(2)
    cfg, _ = build.default_configs()
    sim, d, out = Simulator(*build.load(cfg), cfg), load_dataset(folder), []
    for i in range(0, len(rows), 100):
        q = rows[i:i + 100]
        healthy = []
        for j in q:                                  # cùng hạt giống, chỉ bỏ sẹo khỏi đường dẫn truyền
            rng = np.random.default_rng([cfg["seed"], int(d["scenario_id"][j])])
            sim.sampler(rng)
            a, _ = sim.activation(rng, None)
            r, info = sim.repolarization(rng, a)
            assert abs(info["apd_mean"] - d["apd_mean"][j]) < 1e-3, "bộ dữ liệu không khớp cấu hình hiện tại"
            healthy.append(np.stack([a, r, 0 * a], 1))
        y0 = sim.ecg(np.stack(healthy), "clamped")
        ys = [d[f"ecg_{k}"][q] for k in SCAR_SOURCES]
        out.append(np.stack([np.stack([np.abs(y[:, :, 150:170].mean(2)).max(1), np.abs(y - y0).max((1, 2)),
                                       np.ptp(y, axis=2).max(1)], 1) for y in ys], 1))
    return np.concatenate(out)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/processed/sim")
    ap.add_argument("--jobs", type=int, default=2)
    args = ap.parse_args()
    kind = load_dataset(args.data)["kind"][:]
    rows = np.flatnonzero(kind > 0)
    parts = [rows[i::args.jobs] for i in range(args.jobs)]
    with ProcessPoolExecutor(args.jobs) as pool:
        x = np.concatenate(list(pool.map(measure, [args.data] * args.jobs, parts)))
    k = kind[np.concatenate(parts)]
    for j in (1, 2):
        print(f"\n{KINDS[j]} ({(k == j).sum()} ca): 5%, trung vị, 95% (mV)")
        for c, name in enumerate(SCAR_SOURCES):
            v = x[k == j, c]
            st, change, p2p = (np.percentile(v[:, m], [5, 50, 95]).round(2).tolist() for m in range(3))
            print(f"  {name}: ST {st}, ECG đổi {change}, đỉnh–đỉnh {p2p}, ECG đổi dưới 0,1 mV: {(v[:, 1] < 0.1).mean():.1%}")
