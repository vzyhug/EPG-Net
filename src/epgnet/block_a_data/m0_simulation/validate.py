"""Kiểm định bộ mô phỏng không cần dữ liệu ngoài. So với ECGsim GUI và PTB-XL (DTW, t-test) làm sau."""
import numpy as np

from .scenarios import KINDS


def pearson(x, y):
    x = x - x.mean(-1, keepdims=True)
    y = y - y.mean(-1, keepdims=True)
    return (x * y).sum(-1) / np.sqrt((x * x).sum(-1) * (y * y).sum(-1))


def reference_check(sim):
    """ECG từ a, r gốc của ECGsim qua M6 + M7 của dự án, so với ECG đo thật đi kèm ca. Trả về r (12,)."""
    m, cfg = sim.mesh, sim.cfg
    onset = cfg["activation"]["qrs_onset_ms"]
    lag = onset - m["ref_dep"].min()
    p = np.stack([m["ref_dep"] + lag, m["ref_rep"] + cfg["tmp"]["repol_shift_ms"] + lag, 0 * m["ref_dep"]], 1)
    y = sim.ecg(p[None])[0]
    ref = m["ref_ecg"]
    n = 450
    # Gốc thời gian của bản đo chưa ghi trong file: dò độ trễ cho tương quan trung bình lớn nhất.
    r = [pearson(y[:, :n], ref[:, k:k + n]) for k in range(ref.shape[1] - n)]
    return r[int(np.argmax([v.mean() for v in r]))]


def summarize(data, core_threshold):
    """Bảng số theo loại ca: thời gian khử cực, tái cực muộn nhất, độ lệch ST, biên độ."""
    p, y, kind = data["params"].astype(np.float32), data["ecg_clean"], data["kind"]
    live = p[..., 2] < core_threshold
    a_max = np.where(live, p[..., 0], -np.inf).max(1)
    a_min = np.where(live, p[..., 0], np.inf).min(1)
    r_max = np.where(live, p[..., 1], -np.inf).max(1)
    st = np.abs(y[:, :, 150:170].mean(2)).max(1)
    out = {}
    for k, name in enumerate(KINDS):
        m = kind == k
        if m.any():
            q = lambda v: np.percentile(v[m], [5, 50, 95]).round(2).tolist()  # noqa: E731
            out[name] = dict(n=int(m.sum()), qrs_ms=q(a_max - a_min), last_repol_ms=q(r_max - a_min),
                             st_mv=q(st), peak_to_peak_mv=q(np.ptp(y, axis=2).max(1)))
    return out
