import numpy as np
import pytest

from epgnet.block_a_data.augmentation.amplitude_time import warp
from epgnet.block_a_data.augmentation.compose import Sim2RealAugment
from epgnet.block_a_data.augmentation.lead_mixing import mixing_matrix
from epgnet.block_a_data.augmentation.noise import NstdbNoise, powerline
from epgnet.config import load_config

OPS = ("nstdb", "gaussian", "powerline", "lead_mixing", "amplitude", "time")


def cfg_only(*on):
    c = load_config("configs/data/augmentation.yaml")
    for k in OPS:
        c[k]["p"] = 1.0 if k in on else 0.0
    return c


@pytest.fixture(scope="module")
def fake_bank():
    """Nhiễu tổng hợp thay cho NSTDB: chỉ kiểm tra cách trộn, không kiểm tra nội dung nhiễu."""
    x = np.cumsum(np.random.default_rng(0).standard_normal((2, 20000)), 1)
    return NstdbNoise({"bw": x - x.mean(1, keepdims=True)})


def snr(clean, noisy):
    return 10 * np.log10(np.var(clean, axis=1).mean() / np.var(noisy - clean, axis=1).mean())


@pytest.mark.parametrize("op", ["nstdb", "gaussian"])
def test_noise_hits_requested_snr_and_keeps_lead_relations(batch, fake_bank, op):
    aug, rng = Sim2RealAugment(cfg_only(op), fake_bank), np.random.default_rng(1)
    lo, hi = aug.cfg[op]["snr_db"]
    for y in batch["ecg_clean"][:20]:
        o = aug(rng, y)
        want = o["info"][op][1] if op == "nstdb" else o["info"][op]
        assert lo <= want <= hi and abs(snr(o["target"], o["ecg"]) - want) < 0.05
        assert np.allclose(o["ecg"][2], o["ecg"][1] - o["ecg"][0], atol=1e-4)
        assert np.array_equal(o["target"], y)


def test_powerline_amplitude_and_frequency():
    x = powerline(np.random.default_rng(0), 1000, 1000, [50], [0.05, 0.05])
    assert abs(np.abs(x).max() - 0.05) < 1e-3
    assert (np.abs(np.fft.rfft(x, axis=1)).argmax(1) == 50).all()


def test_mixing_rows():
    M = mixing_matrix(np.random.default_rng(0), 0.15)
    assert np.allclose(M.sum(1), 1) and np.array_equal(M[:6], np.eye(12)[:6]) and np.diag(M).min() >= 0.85


def test_amplitude_and_mixing_leave_target_clean(batch):
    o = Sim2RealAugment(cfg_only("amplitude", "lead_mixing"))(np.random.default_rng(0), batch["ecg_clean"][0])
    assert np.array_equal(o["target"], batch["ecg_clean"][0]) and not np.allclose(o["ecg"], o["target"])


def test_time_warp_moves_labels_with_signal(sim, batch):
    """Dựng lại ECG từ nhãn đã biến đổi phải khớp ECG sạch đã biến đổi."""
    aug, rng = Sim2RealAugment(cfg_only("time")), np.random.default_rng(3)
    for i in range(10):
        o = aug(rng, batch["ecg_clean"][i], batch["params"][i])
        again = sim.ecg(o["params"][None])[0]
        err = np.sqrt(np.mean((again - o["target"]) ** 2)) / np.std(o["target"])
        stale = np.sqrt(np.mean((batch["ecg_clean"][i] - o["target"]) ** 2)) / np.std(o["target"])
        assert err < 0.12 and (err < stale or stale < 0.05)


def test_warp_identity():
    x = np.random.default_rng(0).standard_normal((12, 600))
    assert np.allclose(warp(x, 1.0, 0.0), x)


def test_missing_nstdb_is_reported(tmp_path):
    with pytest.raises(FileNotFoundError, match="NSTDB"):
        NstdbNoise.from_files(tmp_path, ["bw"], 1000)


def test_disabled_is_identity(batch):
    o = Sim2RealAugment(cfg_only())(np.random.default_rng(0), batch["ecg_clean"][0])
    assert np.array_equal(o["ecg"], batch["ecg_clean"][0]) and o["info"]["applied"] == []
