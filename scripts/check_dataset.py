"""Kiểm tra bộ dữ liệu M0 và in bảng số theo từng cách tạo sẹo. Ví dụ: python scripts/check_dataset.py"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np

from epgnet.block_a_data.m0_simulation.simulate import Simulator, load_dataset
from epgnet.block_a_data.m0_simulation.validate import intervals, summarize
from epgnet.block_c_physics.m6_tmp_generator.tmp_generator import SCAR_SOURCES
from epgnet.block_c_physics.mesh import build
from epgnet.config import resolve

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/processed/sim")
    args = ap.parse_args()
    cfg, _ = build.default_configs()
    sim = Simulator(*build.load(cfg), cfg)
    d = load_dataset(resolve(args.data))
    core = cfg["scenarios"]["core_threshold"]
    n, kind, split, seed = len(d["kind"]), d["kind"][:], d["split"][:], d["seed_node"][:]

    for i in range(0, n, 1000):                      # đọc từng phần, không nạp cả bộ vào RAM
        s = slice(i, i + 1000)
        healthy = kind[s] == 0
        assert np.isfinite(d["params"][s]).all()
        for k in SCAR_SOURCES:
            y = d[f"ecg_{k}"][s]
            assert np.isfinite(y).all() and (np.ptp(y, axis=2).max(1) > 0.1).all(), (k, i)
            assert np.allclose(y[healthy], d["ecg_clamped"][s][healthy], atol=1e-4), (k, i)
    assert np.array_equal(np.sort(d["scenario_id"][:]), np.arange(n))

    pick = np.sort(np.random.default_rng(0).choice(n, min(n, 48), replace=False))
    again = sim.run(d["scenario_id"][pick], SCAR_SOURCES)
    assert all(np.allclose(again[k], d[k][pick], atol=1e-3) for k in again), "sinh lại không ra cùng kết quả"

    scar = kind > 0
    sets = [set(seed[scar & (split == j)].ravel().tolist()) - {-1} for j in np.unique(split)]
    assert not any(a & b for i, a in enumerate(sets) for b in sets[i + 1:]), "nút gốc bị trùng giữa các tập"
    print(f"{n} ca, dữ liệu hợp lệ. Chia tập: {np.bincount(split).tolist()}, loại ca: {np.bincount(kind).tolist()}")

    sub = np.sort(np.random.default_rng(1).choice(n, min(n, 4000), replace=False))
    small = {k: d[k][sub] for k in ("params", "kind")}
    for k in SCAR_SOURCES:
        print(f"\n{k} (5%, trung vị, 95%, trên {len(sub)} ca)")
        for name, row in summarize({**small, "e": d[f"ecg_{k}"][sub]}, core, "e").items():
            print(f"  {name}: {row}")

    idx = np.flatnonzero(kind == 0)
    print(f"\nCa bình thường ({len(idx)} ca): 5%, trung vị, 95% (ms)")
    limits = dict(qrs=(80, 110), qt_rms=(350, 450), qt_max=(350, 450))
    for name, v in intervals(d["params"][idx], d["ecg_clamped"][idx]).items():
        lo, hi = limits[name]
        print(f"  {name}: {np.nanpercentile(v, [5, 50, 95]).round(0).tolist()}, "
              f"dưới {lo}: {np.mean(v < lo):.1%}, trên {hi}: {np.mean(v > hi):.1%}")
