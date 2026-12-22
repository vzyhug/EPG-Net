"""Phân lớp nút (nội mạc trái/phải, thượng mạc), xác định thất trái và gán 17 đoạn AHA."""
import numpy as np

LV_ENDO, RV_ENDO, EPI = 0, 1, 2
TERRITORIES = ("LAD", "LCX", "RCA")


def layers(verts, lv_cavity, rv_cavity):
    from .load_ecgsim import _shared_nodes
    layer = np.full(len(verts), EPI, np.int8)
    layer[_shared_nodes(verts, rv_cavity[0])[0]] = RV_ENDO
    layer[_shared_nodes(verts, lv_cavity[0])[0]] = LV_ENDO
    return layer


def lv_axis(verts, lv_cavity):
    """Trục dài thất trái: tâm vòng van → nút nội mạc xa nhất (đỉnh mỏm trong)."""
    from .load_ecgsim import _shared_nodes
    cv, cf = lv_cavity
    idx, on_wall = _shared_nodes(verts, cv)
    mixed = on_wall[cf].any(1) & ~on_wall[cf].all(1)
    rim = np.unique(cf[mixed])
    rim = rim[on_wall[rim]]
    base = cv[rim].mean(0)
    endo = verts[idx]
    apex = endo[np.linalg.norm(endo - base, axis=1).argmax()]
    return base, apex


def aha17(verts, is_lv, base, apex, rv_center, apex_cap=0.10):
    """Nhãn 1–17 cho nút thất trái, 0 cho thành tự do thất phải.

    Góc 0 là hướng vách (về phía tâm thất phải), tăng dần về phía thành trước.
    Vách chiếm 120° (đoạn 2, 3), mỗi đoạn đáy/giữa 60°, mỗi đoạn mỏm 90°.
    """
    axis = base - apex
    length = np.linalg.norm(axis)
    axis = axis / length
    rel = verts - apex
    h = rel @ axis / length                       # 0 ở mỏm trong, 1 ở vòng van
    radial = rel - (rel @ axis)[:, None] * axis
    sept = (rv_center - apex) - ((rv_center - apex) @ axis) * axis
    sept /= np.linalg.norm(sept)
    ant = np.cross(axis, sept)
    if ant @ np.array([1.0, 0.0, 1.0]) < 0:       # thành trước hướng ra trước và lên trên
        ant = -ant
    ang = np.degrees(np.arctan2(radial @ ant, radial @ sept)) % 360

    six = np.array([2, 1, 6, 5, 4, 3])[(ang // 60).astype(int) % 6]
    four = np.array([14, 13, 16, 15])[(((ang + 45) % 360) // 90).astype(int) % 4]
    third = (1 - apex_cap) / 3
    seg = np.where(h < apex_cap, 17,
                   np.where(h < apex_cap + third, four,
                            np.where(h < apex_cap + 2 * third, six + 6, six)))
    return np.where(is_lv, seg, 0).astype(np.int8), h, ang


def territory_of_segments(segments_to_territory):
    """(18,) → chỉ số vùng (0 LAD, 1 LCX, 2 RCA), −1 cho đoạn 0 (thất phải)."""
    out = np.full(18, -1, np.int8)
    for name, segs in segments_to_territory.items():
        out[segs] = TERRITORIES.index(name)
    return out
