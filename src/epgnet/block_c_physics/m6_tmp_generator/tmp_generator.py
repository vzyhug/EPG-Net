"""M6 · Bộ sinh TMP khả vi. Đây là bản cài đặt duy nhất của công thức TMP, M0 cũng gọi hàm này."""
import torch
from torch import nn


def tmp(a, r, s, n_samples, fs_hz=1000, v_rest=-85.0, amplitude=100.0, beta_depol=2.0, beta_repol=0.04):
    """û (B,N,T) mV từ a, r (ms) và s ∈ [0,1], mỗi tham số cỡ (B,N)."""
    t = torch.arange(n_samples, dtype=a.dtype, device=a.device) * (1000.0 / fs_hz)
    up = torch.sigmoid(beta_depol * (t - a.unsqueeze(-1)))
    down = torch.sigmoid(-beta_repol * (t - r.unsqueeze(-1)))        # 1 − σ(β_r (t − r))
    return v_rest + (1 - s).unsqueeze(-1) * amplitude * up * down


class TMPGenerator(nn.Module):
    """params (B,N,3) = [a, r, s] → û (B,N,T)."""

    def __init__(self, tmp_cfg, sampling_cfg):
        super().__init__()
        self.kw = dict(n_samples=sampling_cfg["n_samples"], fs_hz=sampling_cfg["fs_hz"],
                       v_rest=float(tmp_cfg["v_rest_mv"]), amplitude=float(tmp_cfg["amplitude_mv"]),
                       beta_depol=float(tmp_cfg["beta_depol"]), beta_repol=float(tmp_cfg["beta_repol"]))

    def forward(self, params):
        return tmp(*params.unbind(-1), **self.kw)
