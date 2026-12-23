"""M6 · Bộ sinh TMP khả vi. Đây là bản cài đặt duy nhất của công thức TMP, M0 cũng gọi hàm này.

Ba cách mô tả nguồn điện của sẹo (docs/decisions.md, QĐ-003), chọn bằng tmp.scar_source:
- "clamped":  sẹo giữ ở V_rest, û = (1 − s)·u + s·V_rest (công thức đề cương)
- "detour":   sẹo chỉ đổi đường dẫn truyền (qua a, r), û = u
- "neighbor": sẹo mang TMP của mô kề, û = (1 − s)·u + s·W·û, W là trung bình có trọng số các nút kề
"""
import torch
from torch import nn

SCAR_SOURCES = ("clamped", "detour", "neighbor")


def spread_upstroke(a, t, edges, beta):
    """Pha khử cực trải đều theo các cạnh lưới: mỗi nút lấy trung bình σ(β(t − a)) khi a đi thẳng từ a_i tới a_j,
    rồi trung bình trên mọi cạnh nối vào nút. edges (E,2), mỗi cạnh một lần. Tích phân dọc cạnh có dạng đóng.

    Dùng khi so với ECG do ECGsim xuất (docs/decisions.md, QĐ-007). M0 sinh dữ liệu không bật bước này.
    """
    e = torch.as_tensor(edges, dtype=torch.long, device=a.device)
    i, j = torch.cat([e, e.flip(1)]).unbind(1)
    d = a[:, j] - a[:, i]
    d = torch.where(d.abs() < 1e-2, torch.full_like(d, 1e-2), d)
    x = beta * (t - a[:, i].unsqueeze(-1))
    step = beta * d.unsqueeze(-1)
    mean = (nn.functional.softplus(x, threshold=40) - nn.functional.softplus(x - step, threshold=40)) / step
    total = torch.zeros(*a.shape, len(t), dtype=a.dtype, device=a.device).index_add(1, i, mean)
    return total / torch.bincount(i, minlength=a.shape[1]).to(a.dtype).view(1, -1, 1)


def healthy_tmp(a, r, n_samples, fs_hz=1000, v_rest=-85.0, amplitude=100.0, beta_depol=2.0, beta_repol=0.04,
                edges=None):
    """TMP u (B,N,T) mV khi không có sẹo, từ a, r (ms) cỡ (B,N). edges: xem spread_upstroke."""
    t = torch.arange(n_samples, dtype=a.dtype, device=a.device) * (1000.0 / fs_hz)
    if edges is None:
        up = torch.sigmoid(beta_depol * (t - a.unsqueeze(-1)))
    else:
        up = spread_upstroke(a, t, edges, beta_depol)
    down = torch.sigmoid(-beta_repol * (t - r.unsqueeze(-1)))        # 1 − σ(β_r (t − r))
    return v_rest + amplitude * up * down


def apply_scar(u, s, source, v_rest=-85.0, W=None):
    """Đưa sẹo s (B,N) vào TMP mô lành u (B,N,T)."""
    if source == "clamped":
        return v_rest + (1 - s).unsqueeze(-1) * (u - v_rest)
    if source == "detour":
        return u
    if source == "neighbor":
        return torch.stack([_neighbor(ui, si, W) for ui, si in zip(u, s)])
    raise ValueError(f"scar_source phải thuộc {SCAR_SOURCES}, nhận {source!r}")


def _neighbor(u, s, W):
    """Giải chính xác (I − S·W)·û = (I − S)·u, chỉ trên các nút có s > 0. Cần ít nhất một nút s < 1."""
    j = torch.nonzero(s > 0).squeeze(1)
    if len(j) == 0:
        return u
    W = W.to(torch.float64)
    sj, u64 = s[j].to(torch.float64).unsqueeze(1), u.to(torch.float64)
    outside = W[j].clone()
    outside[:, j] = 0
    lhs = torch.eye(len(j), dtype=torch.float64, device=u.device) - sj * W[j][:, j]
    rhs = (1 - sj) * u64[j] + sj * (outside @ u64)
    return u.index_copy(0, j, torch.linalg.solve(lhs, rhs).to(u.dtype))


def tmp(a, r, s, n_samples, source="clamped", W=None, v_rest=-85.0, **kw):
    return apply_scar(healthy_tmp(a, r, n_samples, v_rest=v_rest, **kw), s, source, v_rest, W)


class TMPGenerator(nn.Module):
    """params (B,N,3) = [a, r, s] → û (B,N,T)."""

    def __init__(self, tmp_cfg, sampling_cfg, W=None):
        super().__init__()
        self.source = tmp_cfg["scar_source"]
        self.v_rest = float(tmp_cfg["v_rest_mv"])
        self.kw = dict(n_samples=sampling_cfg["n_samples"], fs_hz=sampling_cfg["fs_hz"],
                       v_rest=self.v_rest, amplitude=float(tmp_cfg["amplitude_mv"]),
                       beta_depol=float(tmp_cfg["beta_depol"]), beta_repol=float(tmp_cfg["beta_repol"]))
        self.register_buffer("W", None if W is None else torch.as_tensor(W, dtype=torch.float64))

    def forward(self, params, source=None, edges=None):
        a, r, s = params.unbind(-1)
        return apply_scar(healthy_tmp(a, r, **self.kw, edges=edges), s, source or self.source, self.v_rest, self.W)
