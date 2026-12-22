"""Nhiễu thực NSTDB, nhiễu Gauss và nhiễu điện lưới.

Nhiễu được đặt ở 9 điện cực rồi đi qua ma trận chuyển đạo L như tín hiệu thật, nên 12 chuyển đạo
nhiễm nhiễu vẫn thoả III = II − I và aVR + aVL + aVF = 0.
"""
from pathlib import Path

import numpy as np

from ...block_c_physics.m7_forward.leads import lead_matrix

L = lead_matrix()


def snr_scale(signal, noise, snr_db):
    """Hệ số nhân nhiễu để đạt SNR (dB), tính trên công suất gộp 12 chuyển đạo sau khi bỏ trung bình."""
    ps = np.var(signal, axis=-1).mean()
    pn = np.var(noise, axis=-1).mean()
    return 0.0 if pn == 0 else np.sqrt(ps / pn / 10 ** (snr_db / 10))


class NstdbNoise:
    """bank: {loại: (kênh, mẫu)} ở cùng tần số lấy mẫu với ECG."""

    def __init__(self, bank):
        self.bank = bank

    @classmethod
    def from_files(cls, folder, types, fs, cache=None):
        """Đọc bw/em/ma (360 Hz) bằng wfdb, đổi về fs, lưu cache để lần sau không phải đọc lại."""
        if cache is not None and Path(cache).exists():
            with np.load(cache) as z:
                if int(z["fs"]) == fs and all(t in z.files for t in types):
                    return cls({t: z[t] for t in types})
        missing = [t for t in types if not (Path(folder) / f"{t}.hea").exists()]
        if missing:
            raise FileNotFoundError(f"Thiếu bản ghi NSTDB {missing} trong {folder}. "
                                    "Tải từ https://physionet.org/content/nstdb/1.0.0/")
        import wfdb
        from scipy.signal import resample_poly
        bank = {}
        for t in types:
            rec = wfdb.rdrecord(str(Path(folder) / t))
            bank[t] = resample_poly(rec.p_signal.T, fs, int(rec.fs), axis=1).astype(np.float32)
        if cache is not None:
            Path(cache).parent.mkdir(parents=True, exist_ok=True)
            np.savez(cache, fs=fs, **bank)
        return cls(bank)

    def sample(self, rng, n):
        """12 chuyển đạo nhiễu (12,n): mỗi điện cực lấy một đoạn ngẫu nhiên của cùng một loại nhiễu."""
        kind = rng.choice(list(self.bank))
        x = self.bank[kind]
        ch = rng.integers(0, x.shape[0], 9)
        at = rng.integers(0, x.shape[1] - n + 1, 9)
        sign = rng.choice([-1.0, 1.0], 9)
        return L @ np.stack([s * x[c, i:i + n] for c, i, s in zip(ch, at, sign)]), str(kind)


def gaussian(rng, n):
    return L @ rng.standard_normal((9, n))


def powerline(rng, n, fs, freqs, amplitude_mv):
    """Hình sin cùng tần số và pha, biên độ khác nhau giữa các điện cực; chuyển đạo lớn nhất đạt amplitude."""
    f = rng.choice(freqs)
    wave = np.sin(2 * np.pi * f * np.arange(n) / fs + rng.uniform(0, 2 * np.pi))
    gain = L @ rng.uniform(-1, 1, 9)
    return rng.uniform(*amplitude_mv) * gain[:, None] / np.abs(gain).max() * wave
