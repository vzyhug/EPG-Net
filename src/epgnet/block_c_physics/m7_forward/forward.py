"""M7 · Lớp thuận ŷ = g · H · û. H cố định, không học."""
import torch
from torch import nn


class ForwardLayer(nn.Module):
    """H (12,N) tính bằng mV trên 100 mV TMP (đơn vị của ECGsim); û vào bằng mV."""

    def __init__(self, H):
        super().__init__()
        self.register_buffer("H", torch.as_tensor(H))

    def forward(self, u, gain=None):
        y = torch.matmul(self.H.to(u.dtype), u) / 100.0
        if gain is not None:
            y = y * torch.as_tensor(gain, dtype=u.dtype, device=u.device).view(-1, 1, 1)
        return y
