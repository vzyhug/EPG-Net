"""Bước 1 của M0: thời điểm khử cực a (ms).

Hai chế độ:
- "template": a = a_ECGsim · k + [D(có sẹo, có nhiễu khởi phát) − D(bình thường)]. D là Dijkstra đa nguồn
  trên lưới, nên sẹo chỉ làm trễ những nút mà sóng phải đi vòng. Nhịp bình thường giữ đúng trình tự
  của ECGsim, vốn cho ECG khớp với bản đo thật.
- "foci": a = D, tức Dijkstra thuần từ 3–5 ổ khởi phát như chữ trong đề cương. QRS kéo dài và
  biên độ V2–V3 quá lớn so với ECG đo (docs/decisions.md, QĐ-002).
"""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra


class ActivationModel:
    def __init__(self, mesh, cfg):
        self.cfg = cfg
        self.n = len(mesh["verts"])
        self.edges = np.vstack([mesh["edges_tan"], mesh["edges_wall"]])
        self.time = np.r_[mesh["len_tan"] / cfg["v_tangential_m_s"], mesh["len_wall"] / cfg["v_transmural_m_s"]]
        self.endo = np.flatnonzero(mesh["is_endo"])
        self.ref = mesh["ref_dep"] - mesh["ref_dep"].min()
        self.sites = self._breakthrough_sites(mesh)
        self.base = self._solve(self.sites, self.ref[self.sites], None)

    def _breakthrough_sites(self, mesh):
        """Các cực tiểu địa phương của a_ECGsim trên nội mạc, sớm nhất trước."""
        i, j = mesh["edges_tan"].T
        lowest = np.full(self.n, np.inf)
        np.minimum.at(lowest, i, self.ref[j])
        np.minimum.at(lowest, j, self.ref[i])
        m = self.endo[self.ref[self.endo] <= lowest[self.endo]]
        return m[np.argsort(self.ref[m])][: self.cfg["n_initiation_sites"][1]]

    def _solve(self, src, onset, blocked):
        """Dijkstra từ một nút ảo nối tới các ổ khởi phát. blocked: mặt nạ nút bị loại khỏi đồ thị."""
        e, t = self.edges, self.time
        if blocked is not None:
            keep = ~blocked[e].any(1)
            e, t = e[keep], t[keep]
            ok = ~blocked[src]
            src, onset = src[ok], onset[ok]
        i = np.r_[e[:, 0], np.full(len(src), self.n)]
        j = np.r_[e[:, 1], src]
        w = np.r_[t, onset + 1e-6]                 # +1e-6: scipy coi trọng số 0 là không có cạnh
        g = coo_matrix((w, (i, j)), shape=(self.n + 1, self.n + 1)).tocsr()
        return dijkstra(g, directed=False, indices=self.n)[: self.n]

    def __call__(self, rng, core=None):
        """Trả về (a, thông tin). Nút lõi sẹo nhận giá trị nội suy từ mô lành quanh nó (xem fill)."""
        c = self.cfg
        k = 1 / (1 + rng.uniform(-c["v_jitter"], c["v_jitter"]))
        n_site = min(int(rng.integers(c["n_initiation_sites"][0], c["n_initiation_sites"][1] + 1)), len(self.sites))
        onset = self.ref[self.sites].copy()
        moved = rng.choice(len(self.sites), n_site, replace=False)
        if c["mode"] == "foci":
            src = self.sites[moved]
            d = self._solve(src, rng.uniform(*c["onset_jitter_ms"], n_site), core)
        else:
            src = self.sites
            onset[moved] += rng.uniform(*c["onset_jitter_ms"], n_site)
            d = self._solve(src, onset, core)

        reached = np.isfinite(d)
        if not reached.any():
            raise RuntimeError("Sẹo chặn mọi ổ khởi phát")
        n_isolated = int((~reached & ~core).sum()) if core is not None else 0
        if not reached.all():
            # Quy ước nhãn: nút không được kích hoạt nhận thời điểm sóng sẽ tới nếu mô còn dẫn truyền.
            # Giá trị này không ảnh hưởng ECG khi s = 1 và phải bị che (mask) trong loss của a, r.
            src = np.flatnonzero(reached)
            d = self._solve(src, d[src], None)
        a = d * k if c["mode"] == "foci" else (self.ref + d - self.base) * k
        return a - a[reached].min() + c["qrs_onset_ms"], dict(v_scale=1 / k, n_isolated=n_isolated)
