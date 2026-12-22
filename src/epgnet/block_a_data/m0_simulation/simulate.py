"""Vòng lặp sinh dữ liệu của M0: kịch bản → a → r → TMP (M6) → ECG sạch (M7) → nhãn."""
from pathlib import Path

import numpy as np
import torch

from ...block_c_physics.m6_tmp_generator.tmp_generator import TMPGenerator, apply_scar, healthy_tmp
from ...block_c_physics.m7_forward.forward import ForwardLayer
from ...block_c_physics.mesh.graph import neighbor_average
from .activation import ActivationModel
from .repolarization import RepolarizationModel
from .scenarios import ScenarioSampler, labels


class Simulator:
    def __init__(self, mesh, H, cfg):
        self.mesh, self.cfg = mesh, cfg
        self.sampler = ScenarioSampler(mesh, cfg["scenarios"], cfg["split"], cfg["seed"])
        self.activation = ActivationModel(mesh, cfg["activation"])
        self.repolarization = RepolarizationModel(mesh, cfg["repolarization"], cfg["tmp"])
        W = neighbor_average(len(mesh["verts"]), np.vstack([mesh["edges_tan"], mesh["edges_wall"]]),
                             np.r_[mesh["len_tan"], mesh["len_wall"]])
        self.tmp = TMPGenerator(cfg["tmp"], cfg["sampling"], W)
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
    def ecg(self, params, source=None, batch=16):
        """params (n,N,3) → ECG sạch (n,12,T) mV. source: cách tạo sẹo, mặc định theo cấu hình."""
        p = torch.as_tensor(np.asarray(params), dtype=torch.float32)
        return torch.cat([self.forward_layer(self.tmp(b, source)) for b in p.split(batch)]).numpy()

    @torch.no_grad()
    def ecg_all(self, params, sources, batch=4):
        """Như ecg nhưng cho nhiều cách tạo sẹo, chỉ tính TMP mô lành một lần."""
        out = {k: [] for k in sources}
        for b in torch.as_tensor(np.asarray(params), dtype=torch.float32).split(batch):
            a, r, s = b.unbind(-1)
            u = healthy_tmp(a, r, **self.tmp.kw)
            for k in sources:
                out[k].append(self.forward_layer(apply_scar(u, s, k, self.tmp.v_rest, self.tmp.W)))
        return {k: torch.cat(v).numpy() for k, v in out.items()}

    def run(self, indices, sources=None):
        """sources=None: một mảng ecg_clean theo cấu hình. Có danh sách: mỗi cách một mảng ecg_<cách>."""
        cases = [self.case(int(i)) for i in indices]
        out = {k: np.stack([c[k] for c in cases]) for k in cases[0]}
        if sources is None:
            out["ecg_clean"] = self.ecg(out["params"])
        else:
            out.update({f"ecg_{k}": v for k, v in self.ecg_all(out["params"], sources).items()})
        out["params"] = out["params"].astype(np.float16)
        return out


class Store:
    """Ghi dần theo lô vào thư mục, mỗi trường một file .npy (đọc lại bằng np.load(..., mmap_mode="r")).

    File DONE chỉ được ghi khi đủ số ca, để phân biệt với bộ dữ liệu bị ngắt giữa chừng.
    """

    def __init__(self, folder, n):
        self.folder, self.n, self.at, self.files = Path(folder), n, 0, {}
        self.folder.mkdir(parents=True, exist_ok=True)
        (self.folder / "DONE").unlink(missing_ok=True)

    def append(self, block):
        k = len(block["scenario_id"])
        for name, v in block.items():
            if name not in self.files:
                self.files[name] = np.lib.format.open_memmap(
                    self.folder / f"{name}.npy", "w+", v.dtype, (self.n, *v.shape[1:]))
            self.files[name][self.at:self.at + k] = v
        self.at += k

    def close(self):
        for f in self.files.values():
            f.flush()
        if self.at != self.n:
            raise RuntimeError(f"Mới ghi {self.at}/{self.n} ca")
        (self.folder / "DONE").write_text(f"{self.n}\n")


def load_dataset(folder):
    folder = Path(folder)
    if not (folder / "DONE").exists():
        raise FileNotFoundError(f"{folder} chưa có hoặc sinh chưa xong")
    return {f.stem: np.load(f, mmap_mode="r") for f in sorted(folder.glob("*.npy"))}
