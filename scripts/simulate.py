"""Sinh dữ liệu M0. Ví dụ: python scripts/simulate.py --n 500 --out data/interim/sim_pilot.npz"""
import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
from joblib import Parallel, delayed

from epgnet.block_a_data.m0_simulation.simulate import Simulator, Store
from epgnet.block_c_physics.mesh import build
from epgnet.config import resolve

_SIM = None


def _block(indices):
    global _SIM
    if _SIM is None:
        import torch
        torch.set_num_threads(1)
        cfg, _ = build.default_configs()
        _SIM = Simulator(*build.load(cfg), cfg)
    return _SIM.run(indices)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")   # console Windows mặc định không in được tiếng Việt
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, help="số ca, mặc định theo cấu hình")
    ap.add_argument("--out", default="data/processed/sim.h5")
    ap.add_argument("--jobs", type=int, default=4)
    args = ap.parse_args()
    cfg, _ = build.default_configs()
    n = args.n or cfg["scenarios"]["n_cases"]
    blocks = np.array_split(np.arange(n), max(1, n // 64))
    t0 = time.time()
    store = Store(resolve(args.out), n)
    for b in Parallel(n_jobs=args.jobs, return_as="generator")(delayed(_block)(b) for b in blocks):
        store.append(b)
    store.close()
    print(f"{n} ca → {args.out} trong {time.time() - t0:.0f} s")
