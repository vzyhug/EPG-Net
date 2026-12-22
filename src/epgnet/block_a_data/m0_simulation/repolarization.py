"""Bước 2 của M0: thời điểm tái cực r = a + APD."""
import numpy as np


class RepolarizationModel:
    """APD nền lấy từ ECGsim (đã có gradient đáy–mỏm và nội–thượng mạc), thêm biến thiên theo ca."""

    def __init__(self, mesh, cfg, tmp_cfg):
        self.cfg = cfg
        apd = mesh["ref_rep"] - mesh["ref_dep"] + tmp_cfg["repol_shift_ms"]
        self.mean = apd.mean()
        self.shape = apd - self.mean
        h = mesh["lv_height"]
        self.apex_base = np.clip(h, 0, 1) - np.clip(h, 0, 1).mean()      # đáy > 0
        endo = mesh["is_endo"].astype(float)
        self.endo_epi = endo - endo.mean()                               # nội mạc > 0

    def __call__(self, rng, a):
        c = self.cfg
        lo, hi = c["apd_ms"]
        if "apd_jitter" in c:      # cách của simulation_v1.yaml: dao động quanh APD của ECGsim rồi cắt
            mean = np.clip(self.mean * (1 + rng.uniform(-c["apd_jitter"], c["apd_jitter"])), lo, hi)
        else:
            mean = rng.uniform(lo, hi)
        apd = mean + self.shape
        j = c["gradient_jitter_ms"]
        if c["gradient"]["apex_base"]:
            apd = apd + rng.uniform(-j, j) * self.apex_base
        if c["gradient"]["endo_epi"]:
            apd = apd + rng.uniform(-j, j) * self.endo_epi
        return a + apd, dict(apd_mean=float(mean))
