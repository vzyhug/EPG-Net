"""Vòng lặp sinh dữ liệu của M0: kịch bản → a → r → TMP (M6) → ECG sạch (M7) → nhãn."""
from pathlib import Path

import numpy as np
import torch

from ...block_c_physics.m6_tmp_generator.tmp_generator import TMPGenerator
from ...block_c_physics.m7_forward.forward import ForwardLayer
from .activation import ActivationModel
from .repolarization import RepolarizationModel
from .scenarios import ScenarioSampler, labels


class Simulator:
    def __init__(self, mesh, H, cfg):
        self.mesh, self.cfg = mesh, cfg
        self.sampler = ScenarioSampler(mesh, cfg["scenarios"], cfg["split"], cfg["seed"])
        self.activation = ActivationModel(mesh, cfg["activation"])
        self.repolarization = RepolarizationModel(mesh, cfg["repolarization"], cfg["tmp"])
        self.tmp = TMPGenerator(cfg["tmp"], cfg["sampling"])
        self.forward_layer = ForwardLayer(np.asarray(H, np.float32))

    def case(self, index):
        """Một ca. Hạt giống phụ thuộc (seed, index) nên chạy song song hay tuần tự cho cùng kết quả."""
        rng = np.random.default_rng([self.cfg["seed"], index])
        sc = self.sampler(rng)
        s = sc["s"]
        core = s >= self.cfg["scenarios"]["core_threshold"]
        a, ia = self.activation(rng, core if core.any() else None)
        r, ir = self.repolarization(rng, a)
        seg17, trans, frac = labels(s, self.mesh, self.cfg["labels"])
        return dict(params=np.stack([a, r, s], 1).astype(np.float32), seg17=seg17, territory=sc["territory"],
                    transmural=trans, lv_fraction=np.float32(frac), kind=np.uint8(sc["kind"]),
                    split=np.uint8(sc["split"]), seed_node=sc["seeds"].astype(np.int16),
                    v_scale=np.float32(ia["v_scale"]), apd_mean=np.float32(ir["apd_mean"]),
                    n_isolated=np.int16(ia["n_isolated"]), scenario_id=np.int32(index))

    @torch.no_grad()
    def ecg(self, params, batch=32):
        """params (n,N,3) → ECG sạch (n,12,T) mV."""
        p = torch.as_tensor(np.asarray(params), dtype=torch.float32)
        return torch.cat([self.forward_layer(self.tmp(b)) for b in p.split(batch)]).numpy()

    def run(self, indices):
        cases = [self.case(int(i)) for i in indices]
        out = {k: np.stack([c[k] for c in cases]) for k in cases[0]}
        out["ecg_clean"] = self.ecg(out["params"]).astype(np.float32)
        out["params"] = out["params"].astype(np.float16)
        return out


class Store:
    """Ghi dần theo lô. Đuôi .h5 theo lược đồ datasets/README.md; .npz dùng cho lô thử nhỏ."""

    META = ("lv_fraction", "kind", "split", "seed_node", "v_scale", "apd_mean", "n_isolated", "scenario_id")

    def __init__(self, path, n):
        self.path, self.n, self.at, self.parts = Path(path), n, 0, []
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.h5 = None
        if self.path.suffix == ".h5":
            import h5py
            self.h5 = h5py.File(self.path, "w")

    def append(self, block):
        if self.h5 is None:
            self.parts.append(block)
            return
        k = len(block["scenario_id"])
        for name, v in block.items():
            key = f"meta/{name}" if name in self.META else name
            if key not in self.h5:
                self.h5.create_dataset(key, (self.n, *v.shape[1:]), v.dtype,
                                       chunks=(min(64, self.n), *v.shape[1:]))
            self.h5[key][self.at:self.at + k] = v
        self.at += k

    def close(self):
        if self.h5 is not None:
            self.h5.close()
        elif self.parts:
            np.savez(self.path, **{k: np.concatenate([p[k] for p in self.parts]) for k in self.parts[0]})
