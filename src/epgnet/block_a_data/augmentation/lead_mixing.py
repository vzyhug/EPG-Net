"""Giả lập đặt lệch điện cực trước tim: V_k' = (1 − w)·V_k + w·V_kề."""
import numpy as np


def mixing_matrix(rng, max_weight):
    """Ma trận (12,12); chuyển đạo chi giữ nguyên, mỗi chuyển đạo V trộn với một chuyển đạo V kề."""
    M = np.eye(12)
    for k in range(6, 12):
        nb = [j for j in (k - 1, k + 1) if 6 <= j < 12]
        w = rng.uniform(0, max_weight)
        M[k, k], M[k, rng.choice(nb)] = 1 - w, w
    return M
