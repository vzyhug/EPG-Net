"""Dựng data/shared/{mesh.npz, H.npy, A_full.npy} từ file ca bệnh ECGsim."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np  # noqa: E402

from epgnet.block_c_physics.mesh import build

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")   # console Windows mặc định không in được tiếng Việt
    cfg, seg2terr = build.default_configs()
    mesh, H, A = build.build(cfg, seg2terr)
    build.save(cfg, mesh, H, A)
    print(f"{len(mesh['verts'])} nút, thất trái {mesh['is_lv'].sum()}, "
          f"cạnh tiếp tuyến {len(mesh['edges_tan'])}, xuyên thành {len(mesh['edges_wall'])}")
    print("Số nút mỗi đoạn 1–17:", np.bincount(mesh["seg_id"], minlength=18)[1:].tolist())
    print(f"|tổng hàng H| lớn nhất: {np.abs(H.sum(1)).max():.1e}")
