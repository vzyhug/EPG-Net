import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))


@pytest.fixture(scope="session")
def sim():
    from epgnet.block_a_data.m0_simulation.simulate import Simulator
    from epgnet.block_c_physics.mesh import build
    cfg, _ = build.default_configs()
    try:
        mesh, H = build.load(cfg)
    except FileNotFoundError as e:
        pytest.skip(str(e))
    return Simulator(mesh, H, cfg)


@pytest.fixture(scope="session")
def batch(sim):
    return sim.run(np.arange(160))
