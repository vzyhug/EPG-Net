"""Ma trận tổ hợp L (12×9): 9 điện cực → 12 chuyển đạo, tham chiếu Wilson's Central Terminal."""
import numpy as np

LEADS = ("I", "II", "III", "aVR", "aVL", "aVF", "V1", "V2", "V3", "V4", "V5", "V6")


def lead_matrix():
    """Cột theo thứ tự V1–V6, VR, VL, VF (load_ecgsim.ELECTRODES)."""
    R, L, F = 6, 7, 8
    M = np.zeros((12, 9))
    M[0, [L, R]] = 1, -1                       # I   = L − R
    M[1, [F, R]] = 1, -1                       # II  = F − R
    M[2, [F, L]] = 1, -1                       # III = F − L
    M[3, [R, L, F]] = 1, -0.5, -0.5            # aVR
    M[4, [L, R, F]] = 1, -0.5, -0.5            # aVL
    M[5, [F, R, L]] = 1, -0.5, -0.5            # aVF
    for k in range(6):                         # V_k − WCT
        M[6 + k, k] = 1
        M[6 + k, [R, L, F]] -= 1 / 3
    return M
