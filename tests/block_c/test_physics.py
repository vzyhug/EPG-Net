import numpy as np
import pytest
import torch

from epgnet.block_a_data.m0_simulation.validate import compare_ecgsim_export, reference_check
from epgnet.block_c_physics.m6_tmp_generator.tmp_generator import apply_scar, tmp
from epgnet.block_c_physics.m7_forward.leads import lead_matrix
from epgnet.config import resolve


def test_lead_matrix_einthoven():
    L = lead_matrix()
    assert np.allclose(L.sum(1), 0)
    assert np.allclose(L[2], L[1] - L[0])
    assert np.allclose(L[3:6].sum(0), 0)


def test_transfer_rows_sum_to_zero(sim):
    assert sim.forward_layer.H.sum(1).abs().max() < 1e-4


def test_tmp_gradcheck():
    g = torch.Generator().manual_seed(0)
    a = (20 + 10 * torch.rand(2, 3, dtype=torch.double, generator=g)).requires_grad_()
    r = (60 + 10 * torch.rand(2, 3, dtype=torch.double, generator=g)).requires_grad_()
    s = torch.rand(2, 3, dtype=torch.double, generator=g).requires_grad_()
    assert torch.autograd.gradcheck(lambda *x: tmp(*x, 100), (a, r, s))


def test_tmp_levels():
    a, r = torch.tensor([[10.0, 10.0]]), torch.tensor([[300.0, 300.0]])
    u = tmp(a, r, torch.tensor([[0.0, 1.0]]), 600, beta_repol=0.034)[0]
    assert abs(u[0, 50] - 15) < 0.1 and abs(u[0, 0] + 85) < 0.1 and abs(u[0, -1] + 85) < 0.1
    assert torch.allclose(u[1], torch.full((600,), -85.0))


def test_mesh(sim):
    m = sim.mesh
    assert ((m["seg_id"] > 0) == m["is_lv"]).all()
    assert (np.bincount(m["seg_id"], minlength=18)[1:] > 10).all()
    c = {k: m["verts"][m["seg_id"] == k].mean(0) for k in range(1, 18)}
    assert c[1][2] > c[4][2] and c[7][0] > c[10][0]        # thành trước ở trên/trước thành dưới
    assert c[6][1] > c[3][1] and c[12][1] > c[9][1]        # thành bên ở bên trái vách
    assert c[17][2] < c[1][2]                              # mỏm ở dưới đáy


def test_reference_ecg_matches_recording(sim):
    assert reference_check(sim).min() > 0.93


def test_matches_ecgsim_export(sim):
    folder = resolve("data/raw/ecgsim/validation/01_normal/normal_young_male")
    if not folder.exists():
        pytest.skip("Chưa có ca xuất từ ECGsim")
    out = compare_ecgsim_export(sim, folder)
    assert out["h_max_diff"] < 1e-6
    assert out["r"].min() >= 0.98          # tiêu chí trong README của M0 và M7
    assert np.allclose(out["stt_gain"], 0.8, atol=0.005)      # ECGsim nhân thêm 0,8 khi xuất ECG
    assert abs(out["measured_gain"] - 1) < 0.05               # thang của dự án khớp ECG đo thật


def _ring_w(n=8):
    W = torch.zeros(n, n, dtype=torch.double)
    for i in range(n):
        W[i, (i + 1) % n] = W[i, (i - 1) % n] = 0.5
    return W


def test_neighbor_scar_gradcheck():
    g = torch.Generator().manual_seed(0)
    u = torch.rand(2, 8, 4, dtype=torch.double, generator=g).requires_grad_()
    s = (0.1 + 0.8 * torch.rand(2, 8, dtype=torch.double, generator=g)).requires_grad_()
    assert torch.autograd.gradcheck(lambda u, s: apply_scar(u, s, "neighbor", W=_ring_w()), (u, s))


def test_neighbor_scar_solves_its_equation(sim, batch):
    i = int(np.flatnonzero(batch["kind"] == 2)[0])
    a, r, s = torch.as_tensor(batch["params"][i:i + 1].astype(np.float64)).unbind(-1)
    W = sim.tmp.W
    u = tmp(a, r, 0 * s, 600)
    v = apply_scar(u, s, "neighbor", W=W)
    rest = v[0] - (1 - s[0, :, None]) * u[0] - s[0, :, None] * (W @ v[0])
    assert rest.abs().max() < 1e-6 and torch.equal(v[0][s[0] == 0], u[0][s[0] == 0])


def test_uniform_tissue_makes_no_boundary_only_without_clamping():
    u, s = torch.full((1, 8, 3), 15.0, dtype=torch.double), torch.zeros(1, 8, dtype=torch.double)
    s[0, 2:5] = 1
    assert torch.allclose(apply_scar(u, s, "neighbor", W=_ring_w()), u)
    assert torch.allclose(apply_scar(u, s, "clamped")[0, 3], torch.full((3,), -85.0, dtype=torch.double))
