import numpy as np
import pytest

from epgnet.block_a_data.m0_simulation.scenarios import labels
from epgnet.block_a_data.m0_simulation.simulate import Store, load_dataset
from epgnet.block_a_data.m0_simulation.validate import intervals
from epgnet.block_c_physics.m6_tmp_generator.tmp_generator import SCAR_SOURCES


def test_shapes_and_ranges(sim, batch):
    n, N = len(batch["kind"]), len(sim.mesh["verts"])
    assert batch["params"].shape == (n, N, 3) and batch["ecg_clean"].shape == (n, 12, 600)
    p = batch["params"].astype(float)
    assert np.isfinite(p).all() and np.isfinite(batch["ecg_clean"]).all()
    assert (p[..., 1] > p[..., 0]).all() and p[..., 2].min() >= 0 and p[..., 2].max() <= 1
    assert (p[..., 2][:, ~sim.mesh["is_lv"]] == 0).all()
    assert np.abs(batch["ecg_clean"][:, :, 0]).max() < 0.01     # đường đẳng điện trước QRS


def test_scar_size_type_and_labels(sim, batch):
    k, f = batch["kind"], batch["lv_fraction"]
    assert (f[k == 0] == 0).all() and (batch["seg17"][k == 0] == 0).all()
    assert (f[k > 0] > 0.025).all() and (f <= sim.cfg["scenarios"]["lv_fraction"][1] + 0.01).all()
    outer = sim.mesh["is_lv"] & ~sim.mesh["is_endo"]
    s = batch["params"][..., 2]
    assert (s[k == 1][:, outer] == 0).all() and (s[k == 2][:, outer].max(1) > 0.5).all()
    assert (batch["seg17"][k > 0].sum(1) > 0).all()


def test_label_needs_minimum_nodes(sim):
    m, cfg = sim.mesh, sim.cfg["labels"]
    need = round(2 * len(m["verts"]) / 576)
    nodes = np.flatnonzero(m["seg_id"] == 7)
    for n, want in ((need - 1, 0), (need, 1)):
        s = np.zeros(len(m["verts"]))
        s[nodes[:n]] = 1
        assert labels(s, m, cfg)[0][6] == want


def test_split_has_no_seed_leak(sim, batch):
    owner = sim.sampler.seed_split
    for i in range(len(batch["kind"])):
        seeds = batch["seed_node"][i]
        assert (owner[seeds[seeds >= 0]] == batch["split"][i]).all()
        for t in range(3):
            assert (seeds[t] >= 0) == bool(batch["territory"][i, t])
            assert seeds[t] < 0 or sim.mesh["territory"][seeds[t]] == t


def test_reproducible_regardless_of_order(sim):
    a, b = sim.case(7), sim.run([3, 7])
    assert np.array_equal(a["params"].astype(np.float16), b["params"][1])


def test_scar_delays_but_never_speeds_up(sim):
    """Cùng số ngẫu nhiên, chỉ khác lõi sẹo: không nút lành nào được khử cực sớm hơn."""
    m = sim.mesh
    core = (m["seg_id"] == 7) | (m["seg_id"] == 13)
    act = sim.activation
    d0 = act._solve(act.sites, act.ref[act.sites], None)
    d1 = act._solve(act.sites, act.ref[act.sites], core)
    assert (d1[~core] >= d0[~core] - 1e-9).all() and (d1[~core] > d0[~core] + 1).any()
    assert np.isinf(d1[core]).all()


def test_three_sources_share_scars_and_differ_in_st(sim):
    d = sim.run(np.arange(40), SCAR_SOURCES)
    st = {k: np.abs(d[f"ecg_{k}"][:, :, 150:170].mean(2)).max(1) for k in SCAR_SOURCES}
    healthy, sub = d["kind"] == 0, d["kind"] == 1
    for k in SCAR_SOURCES:
        assert np.allclose(d[f"ecg_{k}"], sim.ecg(d["params"].astype(np.float32), k), atol=0.05)
        assert np.allclose(d[f"ecg_{k}"][healthy], d["ecg_clamped"][healthy], atol=1e-5)
    assert np.median(st["clamped"][sub]) > 1 and np.median(st["neighbor"][sub]) < 0.2


def test_store_roundtrip_and_incomplete_is_rejected(sim, tmp_path):
    d = sim.run(np.arange(6), SCAR_SOURCES)
    store = Store(tmp_path / "x", 6)
    store.append({k: v[:4] for k, v in d.items()})
    with pytest.raises(RuntimeError):
        store.close()
    with pytest.raises(FileNotFoundError):
        load_dataset(tmp_path / "x")
    store.append({k: v[4:] for k, v in d.items()})
    store.close()
    back = load_dataset(tmp_path / "x")
    assert set(back) == set(d) and all(np.array_equal(back[k], d[k]) for k in d)


def test_normal_cases_have_plausible_qrs_and_qt(sim):
    d = sim.run(np.arange(300))
    m = d["kind"] == 0
    v = intervals(d["params"][m], d["ecg_clean"][m])
    assert 80 <= np.median(v["qrs"]) <= 110 and v["qrs"].max() < 125
    assert 350 <= np.median(v["qt_rms"]) <= 450 and v["qt_rms"].min() > 330
