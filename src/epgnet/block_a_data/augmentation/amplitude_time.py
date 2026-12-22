"""Biến đổi biên độ và thời gian."""
import numpy as np


def amplitude_gain(rng, global_range, per_lead_range):
    return rng.uniform(*global_range) * rng.uniform(*per_lead_range, 12)


def warp(x, scale, shift):
    """t' = scale·t + shift (tính theo mẫu). Ngoài biên giữ giá trị đầu/cuối."""
    n = x.shape[-1]
    src = (np.arange(n) - shift) / scale
    i = np.clip(np.floor(src).astype(int), 0, n - 2)
    f = np.clip(src - i, 0, 1)
    return x[..., i] * (1 - f) + x[..., i + 1] * f


def warp_params(params, scale, shift_ms):
    """Cùng phép biến đổi cho nhãn: a' = scale·a + shift, r' = scale·r + shift, s giữ nguyên."""
    out = np.array(params, dtype=np.float32)
    out[..., :2] = out[..., :2] * scale + shift_ms
    return out
