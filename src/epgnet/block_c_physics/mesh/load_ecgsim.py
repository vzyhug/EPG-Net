"""Đọc file ca bệnh .ECGsimcase của ECGsim 3.x (định dạng nhị phân, không có tài liệu công khai).

Định dạng suy ra từ chính file: mỗi đối tượng bắt đầu bằng tên lớp dạng chuỗi
(u32 số byte + UTF-16LE), theo sau là số phiên bản u32 rồi dữ liệu little-endian:

    PMatrix         ver, rows, cols, float32[rows*cols]
    PVector         ver, n, float32[n]
    PGeometry       ver, u32, n, float32[n,3], m, u32[m,3]
    PGraphGeometry  ver, float32, u32, n, float32[n,3], m, u32[m,3]

Quy ước toạ độ của ECGsim: x ra trước, y sang trái, z lên đầu, đơn vị mm.
Điện thế trong file tính theo đơn vị 100 mV đối với TMP (−0,85 → −85 mV).
"""
import struct
from dataclasses import dataclass
from pathlib import Path

import numpy as np

ELECTRODES = ("V1", "V2", "V3", "V4", "V5", "V6", "VR", "VL", "VF")


@dataclass
class EcgsimCase:
    verts: np.ndarray            # (N,3) mm, mặt kín bao cơ tâm thất
    faces: np.ndarray            # (M,3)
    lv_cavity: tuple             # (verts, faces) buồng máu trái
    rv_cavity: tuple
    thorax: tuple                # (verts, faces)
    A_full: np.ndarray           # (n_thorax, N) ma trận chuyển, tổng mỗi hàng = 0
    electrode_xyz: np.ndarray    # (9,3) theo thứ tự ELECTRODES
    electrode_idx: np.ndarray    # (9,) chỉ số nút trên lồng ngực
    ref_ecg: np.ndarray          # (n_thorax, T) điện thế thân đo được đi kèm ca bệnh
    ref_dep: np.ndarray          # (N,) ms
    ref_rep: np.ndarray          # (N,) ms
    beta: tuple                  # (β khử cực, β bình nguyên, β tái cực) của ECGsim


def _tag(name):
    return struct.pack("<I", 2 * len(name)) + name.encode("utf-16le")


def _find_all(buf, name):
    key, out = _tag(name), []
    i = buf.find(key)
    while i >= 0:
        out.append((i, i + len(key)))
        i = buf.find(key, i + len(key))
    return out


def _u32(buf, pos, n=1):
    return struct.unpack_from(f"<{n}I", buf, pos)


def _read_geometries(buf, name, header):
    out = []
    for start, body in _find_all(buf, name):
        pos = body + header
        (n,) = _u32(buf, pos)
        if n == 0:
            continue
        verts = np.frombuffer(buf, "<f4", 3 * n, pos + 4).reshape(n, 3).astype(np.float64)
        pos += 4 + 12 * n
        (m,) = _u32(buf, pos)
        faces = np.frombuffer(buf, "<u4", 3 * m, pos + 4).reshape(m, 3).astype(np.int64)
        if m and faces.max() >= n:
            raise ValueError(f"{name} tại byte {start}: chỉ số tam giác vượt số nút")
        out.append((start, verts, faces))
    return out


def _read_matrices(buf):
    out = []
    for start, body in _find_all(buf, "PMatrix"):
        _, r, c = _u32(buf, body, 3)
        if r * c:
            out.append((start, np.frombuffer(buf, "<f4", r * c, body + 12).reshape(r, c)))
    return out


def _shared_nodes(verts, cavity_verts, tol=1e-2):
    from scipy.spatial import cKDTree
    d, j = cKDTree(verts).query(cavity_verts)
    return j[d < tol], d < tol


def load_ecgsim_case(path) -> EcgsimCase:
    buf = Path(path).read_bytes()
    if not buf.startswith(_tag("PECGsimData")):
        raise ValueError(f"{path} không phải file .ECGsimcase")

    geoms = _read_geometries(buf, "PGeometry", 8)
    graphs = _read_geometries(buf, "PGraphGeometry", 12)
    _, verts, faces = graphs[-1]          # đồ thị đầu là tâm nhĩ (có thể rỗng), sau cùng là tâm thất
    n = len(verts)
    thorax = geoms[0][1:]
    mats = _read_matrices(buf)

    # Ma trận tâm thất → lồng ngực: đúng kích thước và tổng hàng bằng 0.
    cand = [m for _, m in mats if m.shape == (len(thorax[0]), n) and np.abs(m.sum(1)).max() < 1e-2]
    if len(cand) != 1:
        raise ValueError(f"Cần đúng một ma trận chuyển, tìm thấy {len(cand)}")
    A_full = cand[0].astype(np.float64)

    # Hai buồng máu là hai mặt dùng chung nhiều nút nhất với mặt tâm thất.
    shared = [(len(_shared_nodes(verts, v)[0]), v, f) for _, v, f in geoms[1:]]
    cavities = sorted(shared, key=lambda s: -s[0])[:2]
    # Thất trái nằm bên trái (y lớn hơn) và phía sau so với thất phải.
    cavities.sort(key=lambda s: verts[_shared_nodes(verts, s[1])[0]][:, 1].mean())
    rv, lv = cavities[0][1:], cavities[1][1:]

    # 9 điện cực của hệ standard_12.
    name = "standard_12".encode("utf-16le")
    pos = buf.find(name) + len(name)
    (ne,) = _u32(buf, pos)
    if ne != 9:
        raise ValueError(f"standard_12 có {ne} điện cực, mong đợi 9")
    exyz = np.frombuffer(buf, "<f4", 27, pos + 4).reshape(9, 3).astype(np.float64)
    d = np.linalg.norm(thorax[0][None] - exyz[:, None], axis=2)
    if d.min(1).max() > 1.0:
        raise ValueError("Có điện cực không trùng nút lồng ngực")

    # PSource sau cùng (tâm thất): dep, rep, đỉnh, nghỉ, β1, β2, β3; mỗi tham số lưu 2 bản (gốc, đã sửa).
    src = _find_all(buf, "PSource")[-1][0]
    vecs = [np.frombuffer(buf, "<f4", n, b + 8).astype(np.float64)
            for s, b in _find_all(buf, "PVector") if s > src and _u32(buf, b, 2)[1] == n]
    dep, rep, beta = vecs[0], vecs[2], tuple(float(vecs[k][0]) for k in (8, 10, 12))

    return EcgsimCase(verts, faces, lv, rv, thorax, A_full, exyz, d.argmin(1),
                      mats[0][1].astype(np.float64), dep, rep, beta)
