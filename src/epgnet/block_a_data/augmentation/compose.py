"""Ghép các phép tăng cường A2 cho một ca mô phỏng.

Biến đổi thời gian làm đổi thời điểm khử cực/tái cực thật, nên được áp cho cả ECG đầu vào, ECG sạch
(đích L_fwd) và nhãn (a, r). Nhiễu, trộn chuyển đạo và biên độ là sai số phép đo, chỉ áp cho đầu vào.
"""
import numpy as np

from ...config import resolve
from .amplitude_time import amplitude_gain, warp, warp_params
from .lead_mixing import mixing_matrix
from .noise import NstdbNoise, gaussian, powerline, snr_scale


class Sim2RealAugment:
    def __init__(self, cfg, nstdb=None):
        """nstdb: NstdbNoise có sẵn; None thì đọc từ cfg["nstdb"]["dir"] khi p > 0."""
        if cfg["fwd_target"] != "clean":
            raise ValueError("fwd_target phải là clean (đề cương 5.2)")
        self.cfg, self.fs = cfg, cfg["fs_hz"]
        c = cfg["nstdb"]
        if nstdb is None and c["p"] > 0:
            nstdb = NstdbNoise.from_files(resolve(c["dir"]), c["types"], self.fs, resolve(c["cache"]))
        self.nstdb = nstdb

    def __call__(self, rng, ecg_clean, params=None):
        """ecg_clean (12,T) mV, params (N,3). Trả về dict: ecg, target, params, info."""
        c, info = self.cfg, {}
        target = np.asarray(ecg_clean, np.float64)
        on = {k: rng.random() < c[k]["p"] for k in
              ("time", "lead_mixing", "amplitude", "nstdb", "gaussian", "powerline")}
        if on["time"]:
            scale, shift = rng.uniform(*c["time"]["stretch"]), rng.uniform(*c["time"]["shift_ms"])
            target = warp(target, scale, shift * self.fs / 1000)
            if params is not None:
                params = warp_params(params, scale, shift)
            info["time"] = (scale, shift)
        x = target
        if on["lead_mixing"]:
            x = mixing_matrix(rng, c["lead_mixing"]["max_weight"]) @ x
        if on["amplitude"]:
            x = amplitude_gain(rng, c["amplitude"]["global"], c["amplitude"]["per_lead"])[:, None] * x
        signal, n = x, x.shape[-1]
        if on["nstdb"]:
            noise, kind = self.nstdb.sample(rng, n)
            snr = rng.uniform(*c["nstdb"]["snr_db"])
            x = x + snr_scale(signal, noise, snr) * noise
            info["nstdb"] = (kind, snr)
        if on["gaussian"]:
            noise, snr = gaussian(rng, n), rng.uniform(*c["gaussian"]["snr_db"])
            x = x + snr_scale(signal, noise, snr) * noise
            info["gaussian"] = snr
        if on["powerline"]:
            x = x + powerline(rng, n, self.fs, c["powerline"]["freq_hz"], c["powerline"]["amplitude_mv"])
            info["powerline"] = True
        info["applied"] = [k for k, v in on.items() if v]
        return dict(ecg=x.astype(np.float32), target=target.astype(np.float32), params=params, info=info)
