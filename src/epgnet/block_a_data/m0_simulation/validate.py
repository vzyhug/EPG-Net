"""Kiểm định bộ mô phỏng: ECG trong file ca, ca xuất từ ECGsim, bảng số. PTB-XL (DTW, t-test) làm sau."""
from pathlib import Path

import numpy as np
import torch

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


def _t_end(x, search_from):
    """Chân sóng T: giao của tiếp tuyến tại chỗ dốc xuống nhất sau đỉnh T với đường 0."""
    peak = search_from + int(x[search_from:].argmax())
    slope = np.diff(x)
    k = peak + int(slope[peak:].argmin())
    return k - x[k] / slope[k]


def intervals(params, ecg, search_from=180, min_t_mv=0.1):
    """QRS và QT (ms, lấy mẫu 1 kHz) của các ca không có sẹo. params (n,N,3), ecg (n,12,T).

    qrs: khoảng khử cực của tim. qt_rms: đo trên RMS của 12 chuyển đạo. qt_max: chuyển đạo có QT dài nhất,
    bỏ các chuyển đạo có sóng T thấp hơn min_t_mv.
    """
    a = params[..., 0].astype(np.float32)
    onset = a.min(1)
    qt_rms = np.array([_t_end(np.sqrt((y ** 2).mean(0)), search_from) for y in ecg]) - onset
    qt_max = []
    for y in ecg:
        sign = np.sign(y[np.arange(len(y)), search_from + np.abs(y[:, search_from:]).argmax(1)])
        up = y * sign[:, None]
        qt_max.append(max((_t_end(x, search_from) for x in up if x[search_from:].max() > min_t_mv), default=np.nan))
    return dict(qrs=np.ptp(a, axis=1), qt_rms=qt_rms, qt_max=np.array(qt_max) - onset)


def summarize(data, core_threshold, ecg_key="ecg_clean"):
    """Bảng số theo loại ca: thời gian khử cực, tái cực muộn nhất, độ lệch ST, biên độ."""
    p, y, kind = data["params"].astype(np.float32), data[ecg_key], data["kind"]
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


# Thứ tự chuyển đạo trong file xuất standard_12 của ECGsim: I II III V1–V6 aVR aVL aVF.
_ECGSIM_ORDER = [0, 1, 2, 9, 10, 11, 3, 4, 5, 6, 7, 8]


def read_ecgsim_matrix(path):
    """Ma trận nhị phân ECGsim xuất ra: u32 hàng, u32 cột, float32 theo hàng."""
    buf = Path(path).read_bytes()
    r, c = np.frombuffer(buf, "<u4", 2)
    return np.frombuffer(buf, "<f4", offset=8).reshape(r, c).astype(np.float64)


def compare_ecgsim_export(sim, folder):
    """So H, TMP và ECG của dự án với ca xuất từ giao diện ECGsim (File → Export, hệ standard_12).

    ECG ECGsim tính (adaptECG) gồm cả nhịp nhĩ. Phần nhĩ được dựng từ nguồn nhĩ xuất kèm rồi trừ đi;
    phần thất nằm ở cuối, dài bằng số mẫu của nguồn thất.

    Sẹo tạo trong ECGsim bằng cách hạ đỉnh TMP (user.ampl) về điện thế nghỉ ứng với công thức "clamped":
    s = 1 − (đỉnh − nghỉ) / A. Cách "neighbor" không dựng được trong ECGsim nên không so được ở đây.
    """
    folder, cfg = Path(folder), sim.cfg
    beat = folder / "ventricular_beats/beat1"
    dep, rep, peak, rest = (np.loadtxt(beat / f"user.{k}", skiprows=1) for k in ("dep", "rep", "ampl", "rest"))
    if np.abs(rest - cfg["tmp"]["v_rest_mv"]).max() > 0.5:
        raise ValueError(f"{folder}: điện thế nghỉ đã bị đổi, M0 không mô phỏng trường hợp này")
    s = np.clip(1 - (peak - rest) / cfg["tmp"]["amplitude_mv"], 0, 1)
    H_ref = read_ecgsim_matrix(folder / "model/ventricles2standard_12.mat")[_ECGSIM_ORDER]
    source = read_ecgsim_matrix(beat / "user.source")
    n = source.shape[1]
    own = H_ref @ source / 100                      # nguồn và H của chính ECGsim, không qua mã của dự án

    params = np.stack([dep, rep + cfg["tmp"]["repol_shift_ms"], s], 1)
    ecg = sim.ecg(params[None], "clamped")[0][:, :n]
    tmp_ours = sim.tmp(torch.as_tensor(params[None], dtype=torch.float32), "clamped")[0, :, :n].numpy()

    ref = read_ecgsim_matrix(folder / "ecgs/standard_12.adaptECG")[_ECGSIM_ORDER]
    atria = read_ecgsim_matrix(folder / "atrial_beats/beat1/user.source")
    H_atria = read_ecgsim_matrix(folder / "model/atria2standard_12.mat")[_ECGSIM_ORDER]
    p = H_atria @ atria / 100
    ref[:, :p.shape[1]] -= p
    ref = ref[:, ref.shape[1] - n:]
    gain = lambda x, y: float((x * y).sum() / (x * x).sum())  # noqa: E731
    stt = slice(int(dep.max()) + 5, n)              # sau khi khử cực xong
    measured = read_ecgsim_matrix(folder / "ecgs/standard_12.refECG")[_ECGSIM_ORDER]
    shifts = [measured[:, k:k + n] for k in range(measured.shape[1] - n + 1)]
    fits = [(np.mean((m - gain(own, m) * own) ** 2), gain(own, m)) for m in shifts]
    return dict(n_scar=int((s >= 0.5).sum()), qrs_ms=float(np.ptp(dep)),
                h_max_diff=float(np.abs(sim.forward_layer.H.numpy() - H_ref).max()),
                tmp_rmse_mv=float(np.sqrt(np.mean((tmp_ours - source) ** 2))),
                r=pearson(ecg, ref), amplitude_ratio=np.ptp(ecg, axis=1) / np.ptp(ref, axis=1),
                stt_gain=np.array([gain(o[stt], y[stt]) for o, y in zip(own, ref)]),
                measured_gain=min(fits)[1])
