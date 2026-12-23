import shutil

import numpy as np
import pytest
import torch

from epgnet.block_a_data.m0_simulation.validate import check_export, compare_ecgsim_export, read_ecgsim_matrix, reference_check, zone_radius
from epgnet.block_c_physics.m6_tmp_generator.tmp_generator import apply_scar, healthy_tmp, spread_upstroke, tmp
from epgnet.block_c_physics.m7_forward.leads import lead_matrix
from epgnet.config import load_config, resolve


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


def test_spread_upstroke_is_mean_along_edges():
    a = torch.tensor([[20.0, 26.0, 26.0]], dtype=torch.float64)
    t = torch.arange(60, dtype=torch.float64)
    up = spread_upstroke(a, t, [[0, 1], [1, 2]], 2.0)[0]
    u = (torch.arange(4000, dtype=torch.float64) + 0.5) / 4000
    along = torch.sigmoid(2.0 * (t - (20 + 6 * u)[:, None])).mean(0)             # tích phân số dọc cạnh 0–1
    assert torch.allclose(up[0], along, atol=1e-5)
    assert torch.allclose(up[2], torch.sigmoid(2.0 * (t - 26)), atol=1e-2)       # nút kề cùng thời điểm: không đổi
    assert torch.allclose(up[1], (along + up[2]) / 2, atol=1e-2)
    b = torch.tensor([[20.0, 23.0, 27.0]], dtype=torch.float64, requires_grad=True)
    assert torch.autograd.gradcheck(lambda x: healthy_tmp(x, x + 30, 60, edges=[[0, 1], [1, 2]]).sum(-1)[:, :2], (b,))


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
    assert out["r_plain"].min() >= 0.98    # ca bình thường đạt cả khi không dựng lại bước xuất của ECGsim
    assert np.allclose(out["stt_gain"], 0.8, atol=0.005)      # ECGsim nhân thêm 0,8 khi xuất ECG
    assert abs(out["measured_gain"] - 1) < 0.05               # thang của dự án khớp ECG đo thật



def test_compare_reads_scar_from_lowered_plateau(sim, tmp_path):
    """Dựng một ca xuất giả: hạ đỉnh TMP về −85 mV ở một vùng, như thao tác tạo sẹo trong ECGsim."""
    src = resolve("data/raw/ecgsim/validation/01_normal/normal_young_male")
    if not (src / "ecgs/standard_12.adaptECG").exists():
        pytest.skip("chưa có ca xuất từ ECGsim")
    for rel in ("ventricular_beats/beat1", "atrial_beats/beat1", "ecgs", "model"):
        (tmp_path / rel).mkdir(parents=True)
        for f in (src / rel).iterdir():
            if f.stat().st_size < 3_000_000:
                shutil.copy(f, tmp_path / rel / f.name)
    beat = tmp_path / "ventricular_beats/beat1"
    x = sim.mesh["verts"]
    alive = np.where(np.linalg.norm(x - x[1470], axis=1) <= 20, 0.0, 1.0)
    old = read_ecgsim_matrix(beat / "user.source")
    new = -85 + alive[:, None] * (old + 85)
    H = read_ecgsim_matrix(tmp_path / "model/ventricles2standard_12.mat")
    ecg = read_ecgsim_matrix(tmp_path / "ecgs/standard_12.adaptECG")
    ecg[:, -old.shape[1]:] += 0.8 * H @ (new - old) / 100
    for path, m in ((beat / "user.source", new), (tmp_path / "ecgs/standard_12.adaptECG", ecg)):
        path.write_bytes(np.array(m.shape, "<u4").tobytes() + m.astype("<f4").tobytes())
    np.savetxt(beat / "user.ampl", -85 + 100 * alive, header="1500 1", comments="")
    out = compare_ecgsim_export(sim, tmp_path)
    assert out["n_scar"] == int((alive == 0).sum()) > 20
    assert out["r"].min() >= 0.98

    table = load_config("configs/data/ecgsim_cases.yaml")
    case = table["cases"]
    spec = case["08_truoc_nho_xuyen"]

    def problems(spec=spec, **files):
        for k, v in files.items():
            np.savetxt(beat / f"user.{k}", v, header="1500 1", comments="")
        return check_export(sim.mesh, tmp_path, spec, table["points"])[1]

    # ECGsim giảm dần từ tâm ra mép vùng chọn (trợ giúp, mục Transition zone)
    in_lv = sim.mesh["layer"] == 0

    def zone(point, radius, wall="transmural", depth=100):
        node = table["points"][point]
        node = sim.mesh["proj_endo"][node] if wall == "endo" and not in_lv[node] else node
        s = np.clip(1 - np.linalg.norm(x - x[node], axis=1) / radius, 0, 1)
        return 15 - depth * np.where(in_lv | (wall != "endo"), s, 0)

    for name, c in case.items():
        if isinstance(c.get("point"), str):
            assert problems(c, ampl=zone(c["point"], c["radius_mm"], c["wall"])) == [], name
    two = np.minimum(zone("A", 30), zone("C", 30))
    assert problems(case["18_hai_seo"], ampl=two) == []
    assert "multiple regions" in problems(case["18_hai_seo"], ampl=zone("C", 30))[0]
    assert "chỉ có ở mặt trong" in problems(ampl=zone("A", 30, "endo"))[0]
    assert "chỉ có ở mặt trong" in problems(case["02_vach_xuyen"], ampl=zone("F", 50, "endo"))[0]
    assert "cả ở mặt ngoài" in problems(case["09_truoc_nho_noimac"], ampl=zone("A", 30))[0]
    assert "cả ở mặt ngoài" in problems(case["03_vach_noimac"], ampl=zone("F", 50))[0]
    assert "không thấy sẹo" in problems(ampl=np.full(1500, 15.0))[0]
    assert "cần khoảng -85" in problems(ampl=zone("A", 30, depth=50))[0]
    assert "điểm C" in problems(case["14_duoi_xuyen"], ampl=zone("A", 50))[0]
    assert "mm, cần bán kính 60" in problems(case["06_truoc_rong_xuyen"], ampl=zone("A", 30))[0]
    assert "điện thế nghỉ" in problems(ampl=zone("A", 30), rest=np.full(1500, -60.0))[0]


def test_zone_radius_reads_selected_radius():
    d = np.abs(np.arange(41.0)[:, None] - np.arange(41.0)) * 3      # nút cách nhau 3 mm
    side = np.ones(41, bool)
    for radius in (20, 30, 50):
        s = np.clip(1 - d[20] / radius, 0, 1)
        assert abs(zone_radius(s, d, side) - radius) <= 1.5
        assert abs(zone_radius((s > 0).astype(float), d, side) - radius) <= 1.5      # vùng phẳng, không giảm dần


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


def test_endo_ring_over_basal_rim_is_not_an_error(sim, tmp_path):
    """Vòng đi qua mép đáy là đúng thao tác; quên tắt transmural hoặc bấm ở mặt ngoài thì vẫn phải báo."""
    root = resolve("data/raw/ecgsim/validation/01_normal/normal_young_male")
    if not (root / "model/ventricle.dst2d").exists():
        pytest.skip("chưa có ma trận khoảng cách xuất từ ECGsim")
    for rel in ("ventricular_beats/beat1", "atrial_beats/beat1", "model"):
        (tmp_path / rel).mkdir(parents=True)
        for f in (root / rel).glob("ventricle.dst2d" if rel == "model" else "user.[adr]*"):
            shutil.copy(f, tmp_path / rel / f.name)
    dst = read_ecgsim_matrix(root / "model/ventricle.dst2d")
    table = load_config("configs/data/ecgsim_cases.yaml")
    inner = sim.mesh["layer"] == 0

    def ring(node, radius):                                    # hình vòng đo ở ca 10 (QĐ-007)
        return np.tanh(0.0461 * np.clip(radius - dst[node], 0, None)) / np.tanh(0.0461 * radius)

    def problems(spec, s):
        np.savetxt(tmp_path / "ventricular_beats/beat1/user.ampl", 15 - 100 * s, header="1500 1", comments="")
        return check_export(sim.mesh, tmp_path, spec, table["points"])[1]

    for name, spec in table["cases"].items():
        if spec.get("wall") != "endo":
            continue
        node, radius = table["points"][spec["point"]], spec["radius_mm"]
        inside = node if inner[node] else sim.mesh["proj_endo"][node]
        facing = np.flatnonzero(sim.mesh["is_lv"] & ~inner)
        facing = facing[np.linalg.norm(sim.mesh["verts"][facing] - sim.mesh["verts"][inside], axis=1).argmin()]
        s_in, s_out = ring(inside, radius), ring(facing, radius)
        assert problems(spec, s_in) == [], name
        assert any("cả ở mặt ngoài" in p for p in problems(spec, np.maximum(s_in, s_out))), name
        assert any("cả ở mặt ngoài" in p for p in problems(spec, s_out)), name
