"""Kiểm định bộ mô phỏng: ECG trong file ca, ca xuất từ ECGsim, bảng số. PTB-XL (DTW, t-test) làm sau."""
from pathlib import Path

import numpy as np
import torch

from ...block_c_physics.mesh.segments import LV_ENDO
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


def ecgsim_output_filter(y):
    """Bộ lọc suy ra từ ca xuất: ECG xuất ra = 0,2 × tổng 4 mẫu (t−2 … t+1), nên tổng hệ số là 0,8 (QĐ-007)."""
    p = np.pad(y, ((0, 0), (2, 1)), mode="edge")
    return 0.2 * sum(p[:, k:k + y.shape[1]] for k in range(4))


def compare_ecgsim_export(sim, folder):
    """So H, TMP và ECG của dự án với ca xuất từ giao diện ECGsim (File → Export, hệ standard_12).

    ECG ECGsim tính (adaptECG) gồm cả nhịp nhĩ. Phần nhĩ được dựng từ nguồn nhĩ xuất kèm rồi trừ đi;
    phần thất nằm ở cuối, dài bằng số mẫu của nguồn thất.

    Sẹo tạo trong ECGsim bằng cách hạ đỉnh TMP (user.ampl) về điện thế nghỉ ứng với công thức "clamped":
    s = 1 − (đỉnh − nghỉ) / A. Cách "neighbor" không dựng được trong ECGsim nên không so được ở đây.

    ECG xuất ra không bằng H nhân nguồn xuất kèm: ECGsim còn trải pha khử cực sang nút kề và lọc theo thời gian
    (QĐ-007). r tính sau khi M0 đi qua đúng hai bước đó; r_plain là M0 khi không có hai bước này.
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

    spread = sim.tmp(torch.as_tensor(params[None], dtype=torch.float64), "clamped", edges=sim.mesh["edges_tan"])
    as_ecgsim = ecgsim_output_filter(sim.forward_layer(spread)[0, :, :n].numpy())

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
                r=pearson(as_ecgsim, ref), r_plain=pearson(ecg, ref),
                rmse_uv=1000 * np.sqrt(((as_ecgsim - ref) ** 2).mean(1)),
                error_pct=float(100 * np.sqrt(((as_ecgsim - ref) ** 2).sum() / (ref ** 2).sum())),
                amplitude_ratio=np.ptp(ecg, axis=1) / np.ptp(ref, axis=1),
                stt_gain=np.array([gain(o[stt], y[stt]) for o, y in zip(own, ref)]),
                measured_gain=min(fits)[1])


def zone_center(s, dst, side):
    """Nút tâm vùng bị đổi trên một mặt: nút có s lớn nhất. Khi cả vùng cùng s (ca 18, hai vùng sẹo, ECGsim không
    giảm dần ra mép) thì lấy nút nằm sâu nhất, tức xa nút không bị đổi nhất.
    """
    top = np.flatnonzero(side & (s >= s[side].max() - 1e-6))
    return int(top[dst[np.ix_(top, side & (s <= 1e-4))].min(1).argmax()])


def zone_radius(s, dst, side):
    """Bán kính đã chọn trong ECGsim (mm), đọc lại từ vùng bị đổi trên một mặt của thành tim.

    ECGsim đo bán kính men theo bề mặt (ma trận ventricle.dst2d). Ca 10 xuất ở 50 mm: nút xa nhất còn bị đổi
    cách tâm 49,9 mm, nút gần nhất không bị đổi cách 50,1 mm.
    """
    changed = side & (s > 1e-4)
    d = dst[zone_center(s, dst, side)]
    outside = d[side & ~changed].min()
    return float((d[changed & (d < outside)].max() + outside) / 2)


def check_export(mesh, folder, spec, points):
    """Kiểm tra thao tác của một ca xuất từ ECGsim so với bảng trong configs/data/ecgsim_cases.yaml.

    Trả về (measured, problems): số đo được và danh sách lỗi thao tác kèm cách sửa, rỗng nếu đúng.
    """
    folder = Path(folder)

    def read(chamber, k):
        return np.loadtxt(folder / f"{chamber}_beats/beat1/user.{k}", skiprows=1)

    dep, rep, peak, rest = (read("ventricular", k) for k in ("dep", "rep", "ampl", "rest"))
    if len(dep) != len(mesh["verts"]):
        return {}, [f"mở nhầm ca bệnh ({len(dep)} nút): mở normal_young_male rồi làm lại"]
    s = (15 - peak) / 100
    problems = []
    if np.ptp(read("atrial", "ampl")) > 0.5:
        problems.append("đã sửa tâm nhĩ: bấm nút đầu tiên trên thanh công cụ để chuyển sang tâm thất rồi làm lại")
    if np.abs(rest + 85).max() > 0.5:
        problems.append("điện thế nghỉ bị đổi: bỏ chọn mục gộp trong Options > preferences, Reset beat rồi làm lại")
    out = dict(max_s=float(s.max()), n_changed=int((s > 0.02).sum()))

    if "point" not in spec:
        if s.max() > 0.02:
            problems.append("ca này không có sẹo nhưng đỉnh TMP bị đổi: Reset beat rồi làm lại")
        for name, value, x in (("rep_mean_ms", rep.mean(), "repolarization, cột mean"),
                               ("dep_mean_ms", dep.mean(), "depolarization, cột mean"),
                               ("dep_sd_ms", dep.std(), "depolarization, cột s.d.")):
            out[name] = float(value)
            if name in spec and abs(value - spec[name]) > 0.03 * spec[name]:
                problems.append(f"{x} đang là {value:.1f}, cần khoảng {spec[name]:g}")
        return out, problems

    want = (15 - spec["peak_mv"]) / 100
    if s.max() < 0.05:
        return out, problems + ["không thấy sẹo: chưa kéo đỉnh TMP, hoặc bấm Reset beat trước khi Export"]
    if max(np.abs(dep - mesh["ref_dep"]).max(), np.abs(rep - mesh["ref_rep"]).max()) > 1:
        problems.append("thời điểm khử cực hoặc tái cực bị đổi do kéo nhầm tay nắm: Reset beat rồi làm lại")

    x, lv, area = mesh["verts"], mesh["is_lv"].astype(bool), mesh["area"]
    inner = mesh["layer"] == LV_ENDO
    outer = lv & ~inner                            # thượng mạc, và mặt phải của vách
    out["lv_pct"] = float(100 * (s * area)[lv].sum() / area[lv].sum())
    out["lv_pct_half"] = float(100 * area[lv & (s >= 0.5)].sum() / area[lv].sum())

    names = [spec["point"]] if isinstance(spec["point"], str) else spec["point"]
    clicked = np.array([points[k] for k in names])
    nearest = np.linalg.norm(x[:, None] - x[clicked], axis=2).argmin(1)     # mỗi nút thuộc vùng của điểm gần nhất
    out["off_mm"], out["radius_mm"] = 0.0, 0.0
    dst = folder / "model/ventricle.dst2d"
    dst = read_ecgsim_matrix(dst) if dst.exists() else None
    endo = mesh["is_endo"].astype(bool)
    for j, (name, node) in enumerate(zip(names, clicked)):
        at = f" ở điểm {name}" if len(names) > 1 else ""
        si = np.where(nearest == j, s, 0)
        top = si.max()
        if top < 0.05:
            problems.append(f"không thấy sẹo{at}: chọn multiple regions trước khi bấm điểm thứ hai")
            continue
        if abs(top - want) > 0.1:
            problems.append(f"đỉnh TMP tại tâm sẹo{at} là {15 - 100 * top:.0f} mV, cần khoảng {spec['peak_mv']} mV")
        # Hai mặt của thành tim tại điểm bấm
        pair = [node if inner[node] else mesh["proj_endo"][node],
                node if outer[node] else np.flatnonzero(outer)[np.linalg.norm(x[outer] - x[node], axis=1).argmin()]]
        has_in, has_out = (bool((si[side] > 0.3 * top).any()) for side in (inner, outer))
        # Bán kính nhỏ hơn bề dày thành thì sẹo có thể không chạm mặt đối diện dù đã bật transmural.
        reaches = spec["radius_mm"] > 1.4 * np.linalg.norm(x[pair[0]] - x[pair[1]])
        # Vòng chọn đo theo bề mặt nên có thể đi qua mép đáy tim ra mặt ngoài (ca 11, 15). Chỉ là lỗi khi mặt ngoài
        # có sẹo mà vòng tính từ tâm ở mặt trong không tới được (còn bật transmural), hoặc tâm nằm ở mặt ngoài.
        if dst is not None:
            on_inner = si[inner].max() >= 0.98 * top
            peak_node = zone_center(si, dst, inner if on_inner else ~inner)
            far = dst[peak_node] > spec["radius_mm"] + 5
            out["spill_pct"] = max(out.get("spill_pct", 0.0), float(100 * (si * area)[~inner].sum() / (si * area).sum()))
            leaked = not inner[peak_node] or bool((si[outer & far] > 0.05).any())
        else:
            leaked = has_out
        if spec["wall"] == "endo" and leaked:
            problems.append(f"sẹo{at} có cả ở mặt ngoài: cần tắt transmural và để điểm chọn nằm ở mặt trong")
        if spec["wall"] == "transmural" and reaches and not (has_in and has_out):
            problems.append(f"sẹo{at} chỉ có ở {'mặt trong' if has_in else 'mặt ngoài'}: chưa bật transmural")
        center = x[si >= 0.9 * top].mean(0)
        off = float(np.linalg.norm(x[pair] - center, axis=1).min())
        if dst is None:                            # thiếu ma trận khoảng cách: ước lượng theo đường thẳng
            radius = float(np.linalg.norm(x[si > 0.02] - center, axis=1).max())
        else:
            radius = zone_radius(si, dst, endo if has_in else ~endo)
        out["off_mm"], out["radius_mm"] = max(out["off_mm"], off), max(out["radius_mm"], radius)
        if off > 15:
            problems.append(f"tâm sẹo cách điểm {name} {off:.0f} mm: xem lại hình vị trí")
        if not 0.55 * spec["radius_mm"] <= radius <= 1.6 * spec["radius_mm"]:
            problems.append(f"bán kính vùng sẹo{at} khoảng {radius:.0f} mm, cần bán kính {spec['radius_mm']} mm")
    return out, problems
