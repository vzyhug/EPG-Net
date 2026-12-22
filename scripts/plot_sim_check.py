"""Hình kiểm tra M0: ECG bình thường so với bản đo của ECGsim, và độ lệch ST do công thức sẹo ở −85 mV."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from epgnet.block_a_data.m0_simulation.simulate import Simulator  # noqa: E402
from epgnet.block_a_data.m0_simulation.validate import pearson  # noqa: E402
from epgnet.block_c_physics.m7_forward.leads import LEADS  # noqa: E402
from epgnet.block_c_physics.mesh import build  # noqa: E402

BLUE, ORANGE, INK, MUTED = "#257de0", "#f47230", "#191919", "#666666"
SHOW = ("II", "V2", "V4", "V6")

if __name__ == "__main__":
    cfg, _ = build.default_configs()
    mesh, H = build.load(cfg)
    sim = Simulator(mesh, H, cfg)

    lag = cfg["activation"]["qrs_onset_ms"] - mesh["ref_dep"].min()
    ref_params = np.stack([mesh["ref_dep"] + lag,
                           mesh["ref_rep"] + cfg["tmp"]["repol_shift_ms"] + lag, 0 * mesh["ref_dep"]], 1)
    normal = sim.ecg(ref_params[None])[0]
    n = 450
    shifts = range(mesh["ref_ecg"].shape[1] - n)
    k = max(shifts, key=lambda k: pearson(normal[:, :n], mesh["ref_ecg"][:, k:k + n]).mean())
    measured = mesh["ref_ecg"][:, k:k + n]

    # Ca dưới nội tâm mạc có |ST| gần trung vị nhất trong 60 ca đầu.
    data = sim.run(np.arange(60))
    idx = np.flatnonzero(data["kind"] == 1)
    clamped = sim.ecg(data["params"][idx].astype(np.float32), "clamped")
    st = np.abs(clamped[:, :, 150:170].mean(2)).max(1)
    i = idx[np.argsort(st)[len(st) // 2]]
    p = data["params"][i].astype(np.float32)
    spec, other = sim.ecg(p[None], "clamped")[0], sim.ecg(p[None], "neighbor")[0]

    plt.rcParams.update({"font.family": "Segoe UI", "font.size": 10, "text.color": INK,
                         "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED})
    fig, axes = plt.subplots(2, 4, figsize=(12, 6.4), sharex=True, sharey="row")
    rows = (((measured, ORANGE, "ECG lưu trong file ECGsim"), (normal, BLUE, "Mô phỏng của dự án")),
            ((spec, ORANGE, "Sẹo giữ ở −85 mV (công thức đề cương)"),
             (other, BLUE, "Sẹo mang điện thế của mô kề")))
    titles = ("Nhịp bình thường", f"Sẹo dưới nội tâm mạc, {data['lv_fraction'][i]:.0%} thất trái, cùng một ca")
    for r, row in enumerate(rows):
        for c, lead in enumerate(SHOW):
            ax = axes[r, c]
            ax.axhline(0, color="#d9d9d9", lw=0.8, zorder=0)
            for y, color, label in row:
                y = y[LEADS.index(lead)][:n]
                ax.plot(np.arange(len(y)), y, color=color, lw=1.8, label=label)
            ax.set_title(lead, loc="left", fontsize=10, color=INK)
            ax.spines[["top", "right"]].set_visible(False)
            ax.spines[["left", "bottom"]].set_color("#d9d9d9")
            ax.tick_params(length=0)
        axes[r, 0].set_ylabel("mV")
    for c in range(4):
        axes[1, c].set_xlabel("ms")
    fig.subplots_adjust(left=0.05, right=0.99, top=0.85, bottom=0.08, hspace=0.62, wspace=0.08)
    for r, title in enumerate(titles):
        top = axes[r, 0].get_position().y1
        fig.text(0.05, top + 0.095, title, fontsize=12, weight="semibold")
        h, lab = axes[r, 0].get_legend_handles_labels()
        fig.legend(h, lab, loc="upper left", bbox_to_anchor=(0.042, top + 0.092), ncol=2, frameon=False)
    out = Path(__file__).resolve().parents[1] / "reports/figures/m0_kiem_tra.png"
    fig.savefig(out, dpi=170, facecolor="white")
    print(out)
