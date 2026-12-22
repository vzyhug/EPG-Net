"""Bước 3, 5, 6 của M0: kịch bản sẹo s, nhãn và chia tập."""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

from ...block_c_physics.mesh.segments import LV_ENDO, TERRITORIES

SPLITS = ("train", "val", "test")
KINDS = ("normal", "subendocardial", "transmural")


class ScenarioSampler:
    def __init__(self, mesh, cfg, split_cfg, seed):
        self.cfg, self.mesh = cfg, mesh
        self.n = len(mesh["verts"])
        self.lv = np.flatnonzero(mesh["is_lv"])
        self.endo = np.flatnonzero(mesh["layer"] == LV_ENDO)
        self.area = mesh["area"] / mesh["area"][self.lv].sum()
        self.terr = mesh["territory"]
        # Khoảng cách địa lý trên nội mạc thất trái, có phạt khi ra ngoài từng vùng mạch.
        pos = np.full(self.n, -1)
        pos[self.endo] = np.arange(len(self.endo))
        self.pos = pos
        e = pos[mesh["edges_tan"]]
        keep = (e >= 0).all(1)
        e, w = e[keep], mesh["len_tan"][keep]
        self.dist = {}
        for t in range(3):
            out = (self.terr[self.endo[e]] != t).any(1)
            g = coo_matrix((np.where(out, w * cfg["outside_territory_cost"], w), e.T),
                           shape=(len(self.endo),) * 2).tocsr()
            self.dist[t] = dijkstra(g, directed=False)
        # Chia nút gốc theo vùng: mỗi nút gốc chỉ thuộc đúng một tập.
        rng = np.random.default_rng(seed)
        self.names = [TERRITORIES.index(t) for t in cfg["territories"]]
        self.split_ratio = np.array(split_cfg["ratio"], float)
        self.seed_split = np.full(self.n, -1, np.int8)
        for t in self.names:
            nodes = rng.permutation(self.endo[self.terr[self.endo] == t])
            cut = np.round(np.cumsum(self.split_ratio)[:-1] * len(nodes)).astype(int)
            for k, part in enumerate(np.split(nodes, cut)):
                self.seed_split[part] = k

    def __call__(self, rng):
        """Trả về dict: s (N,), territory (3,), seeds (3,), kind, split."""
        c = self.cfg
        split = int(rng.choice(3, p=self.split_ratio))
        s = np.zeros(self.n)
        seeds = np.full(3, -1)
        terr = np.zeros(3, np.uint8)
        if rng.random() < c["p_normal"]:
            return dict(s=s, territory=terr, seeds=seeds, kind=0, split=split)

        kind = KINDS.index(rng.choice(c["types"]))
        n_t = int(rng.integers(2, len(self.names) + 1)) if rng.random() < c["p_multivessel"] else 1
        chosen = rng.choice(self.names, n_t, replace=False)
        lo, hi = c["lv_fraction_subendocardial"] if KINDS[kind] == "subendocardial" else c["lv_fraction"]
        total = rng.uniform(max(lo, 0.03 * n_t), hi)
        share = rng.dirichlet(np.full(n_t, 4.0)) * total
        width = rng.uniform(*c["border_width_mm"]) if c["border_zone"] else 0.0
        for t, frac in zip(chosen, share):
            pool = np.flatnonzero((self.seed_split == split) & (self.terr == t))
            seed = int(rng.choice(pool))
            s = np.maximum(s, self._grow(seed, t, frac, width, KINDS[kind]))
            seeds[t], terr[t] = seed, 1
        return dict(s=s, territory=terr, seeds=seeds, kind=kind, split=split)

    def _grow(self, seed, t, frac, width, kind):
        """Lan từ nút gốc cho tới khi Σ s·diện tích đạt frac của thất trái."""
        d = np.full(self.n, np.inf)
        d[self.lv] = self.dist[t][self.pos[seed], self.pos[self.mesh["proj_endo"][self.lv]]]
        if kind == "subendocardial":
            d[self.mesh["layer"] != LV_ENDO] = np.inf

        def profile(radius):
            if width == 0:
                return (d <= radius).astype(float)
            return np.clip((radius + width / 2 - d) / width, 0, 1)    # dốc tuyến tính quanh bán kính

        lo, hi = 0.0, float(d[np.isfinite(d)].max()) + width
        for _ in range(30):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if profile(mid) @ self.area < frac else (lo, mid)
        return profile(hi)


def labels(s, mesh, cfg):
    """Nhãn mức đoạn từ bản đồ s: seg17 (17,), transmural (17,), % thất trái bị sẹo."""
    seg, area = mesh["seg_id"], mesh["area"]
    n_min = max(1, round(cfg["segment_min_abnormal_nodes"] * len(s) / cfg["segment_ref_n_nodes"]))
    bad = s >= cfg["abnormal_threshold"]
    seg17 = (np.bincount(seg[bad], minlength=18)[1:] >= n_min).astype(np.uint8)
    # Độ xuyên thành: phần sẹo ở lớp ngoài so với lớp trong của cùng đoạn, 0 = chỉ dưới nội mạc.
    inner = mesh["layer"] == LV_ENDO

    def burden(mask):
        return np.bincount(seg[mask], (s * area)[mask], minlength=18)[1:] / \
            np.maximum(np.bincount(seg[mask], area[mask], minlength=18)[1:], 1e-9)

    b_in, b_out = burden(inner), burden(~inner)
    trans = np.where(seg17 == 1, np.clip(b_out / np.maximum(b_in, 1e-9), 0, 1), 0)
    lv = mesh["is_lv"]
    return seg17, trans.astype(np.float32), float((s * area)[lv].sum() / area[lv].sum())
