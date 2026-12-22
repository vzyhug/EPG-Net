"""Cạnh tiếp tuyến, cạnh xuyên thành, diện tích nút và Laplacian của lưới thất."""
import numpy as np
from scipy.sparse import coo_matrix


def inward_normals(verts, faces):
    """Pháp tuyến nút hướng vào trong khối cơ (mặt kín bao cơ tâm thất)."""
    a, b, c = verts[faces[:, 0]], verts[faces[:, 1]], verts[faces[:, 2]]
    fn = np.cross(b - a, c - a)
    if np.einsum("ij,ij->", a, np.cross(b, c)) > 0:   # thể tích dương: pháp tuyến đang hướng ra
        fn = -fn
    nn = np.zeros_like(verts)
    for k in range(3):
        np.add.at(nn, faces[:, k], fn)
    return nn / np.linalg.norm(nn, axis=1, keepdims=True)


def node_areas(verts, faces):
    a, b, c = verts[faces[:, 0]], verts[faces[:, 1]], verts[faces[:, 2]]
    fa = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2
    return np.bincount(faces.ravel(), np.repeat(fa / 3, 3), minlength=len(verts))


def tangential_edges(verts, faces):
    e = np.sort(np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]]), axis=1)
    e = np.unique(e, axis=0)
    return e, np.linalg.norm(verts[e[:, 0]] - verts[e[:, 1]], axis=1)


def cast_through_wall(verts, faces, chunk=256):
    """Bắn tia từ mỗi nút theo pháp tuyến vào khối cơ, trả về (tam giác trúng, độ dày thành mm).

    Tam giác = −1 nếu tia không trúng (không xảy ra với mặt kín, trừ sai số số học).
    """
    d = inward_normals(verts, faces)
    v0 = verts[faces[:, 0]]
    e1, e2 = verts[faces[:, 1]] - v0, verts[faces[:, 2]] - v0
    hit = np.full(len(verts), -1)
    dist = np.full(len(verts), np.inf)
    for s in range(0, len(verts), chunk):
        i = np.arange(s, min(s + chunk, len(verts)))
        p = np.cross(d[i, None], e2[None])                       # Möller–Trumbore
        det = np.einsum("mj,nmj->nm", e1, p)
        with np.errstate(divide="ignore", invalid="ignore"):
            inv = 1 / det
            tv = verts[i, None] - v0[None]
            u = np.einsum("nmj,nmj->nm", tv, p) * inv
            q = np.cross(tv, e1[None])
            v = np.einsum("nj,nmj->nm", d[i], q) * inv
            t = np.einsum("mj,nmj->nm", e2, q) * inv
            ok = (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9) & (t > 1e-3)
        ok &= ~(faces[None] == i[:, None, None]).any(2)          # bỏ tam giác chứa chính nút đó
        t = np.where(ok, t, np.inf)
        j = t.argmin(1)
        dist[i] = t[np.arange(len(i)), j]
        hit[i] = np.where(np.isfinite(dist[i]), j, -1)
    return hit, dist


def transmural_edges(verts, faces, layer, hit, dist, max_mm):
    """Nối mỗi nút với 3 đỉnh của tam giác đối diện nếu thuộc mặt khác và đủ gần."""
    i = np.flatnonzero((hit >= 0) & (dist <= max_mm))
    e = np.stack([np.repeat(i, 3), faces[hit[i]].ravel()], 1)
    e = np.sort(e[layer[e[:, 0]] != layer[e[:, 1]]], axis=1)
    e = np.unique(e, axis=0)
    w = np.linalg.norm(verts[e[:, 0]] - verts[e[:, 1]], axis=1)
    keep = w <= max_mm
    return e[keep], w[keep]


def neighbor_average(n, edges, length):
    """W (n,n): trung bình các nút kề, trọng số 1/khoảng cách, tổng mỗi hàng bằng 1."""
    i, j = edges.T
    W = coo_matrix((np.r_[1 / length, 1 / length], (np.r_[i, j], np.r_[j, i])), shape=(n, n)).toarray()
    return W / W.sum(1, keepdims=True)


def laplacian_eigvecs(n, edges, k):
    """k vector riêng khác hằng đầu tiên của Laplacian chuẩn hoá."""
    i, j = edges.T
    W = coo_matrix((np.ones(2 * len(i)), (np.r_[i, j], np.r_[j, i])), shape=(n, n)).toarray()
    W = (W > 0).astype(float)
    dm = 1 / np.sqrt(W.sum(1))
    _, vec = np.linalg.eigh(np.eye(n) - dm[:, None] * W * dm[None])
    return vec[:, 1:k + 1]
