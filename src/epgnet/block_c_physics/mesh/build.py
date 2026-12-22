"""Dựng mesh.npz, H.npy, A_full.npy từ file ca bệnh ECGsim."""
import numpy as np

from ...config import load_config, resolve
from ..m7_forward.leads import lead_matrix
from . import graph, segments
from .load_ecgsim import load_ecgsim_case


def build(cfg, segments_to_territory):
    g = cfg["geometry"]
    if g["source"] != "ecgsim" or g["forward"] != "ecgsim_transfer":
        raise NotImplementedError("Mới cài phương án ECGsim (QĐ-001)")
    case = load_ecgsim_case(resolve(g["case_file"]))
    verts, faces = case.verts, case.faces
    layer = segments.layers(verts, case.lv_cavity, case.rv_cavity)
    hit, thick = graph.cast_through_wall(verts, faces)
    opposite = np.array([np.bincount(layer[faces[h]], minlength=3).argmax() if h >= 0 else -1 for h in hit])

    lv_endo = np.flatnonzero(layer == segments.LV_ENDO)
    is_lv = (layer == segments.LV_ENDO) | ((opposite == segments.LV_ENDO) & (thick <= g["max_wall_mm"]))
    base, apex = segments.lv_axis(verts, case.lv_cavity)
    rv_center = verts[layer == segments.RV_ENDO].mean(0)
    seg, height, _ = segments.aha17(verts, is_lv, base, apex, rv_center, g["apex_cap"])

    e_tan, w_tan = graph.tangential_edges(verts, faces)
    e_wall, w_wall = graph.transmural_edges(verts, faces, layer, hit, thick, g["max_wall_mm"])

    # Mỗi nút thất trái chiếu về nút nội mạc thất trái đối diện, dùng để sẹo lan theo bề mặt trong.
    d = np.linalg.norm(verts[:, None] - verts[lv_endo][None], axis=2)
    proj = lv_endo[d.argmin(1)]
    for i in np.flatnonzero(is_lv & (layer != segments.LV_ENDO)):
        tri = faces[hit[i]]
        tri = tri[layer[tri] == segments.LV_ENDO]
        if len(tri):
            proj[i] = tri[np.linalg.norm(verts[tri] - verts[i], axis=1).argmin()]
    proj[lv_endo] = lv_endo

    mesh = dict(
        verts=verts, faces=faces, seg_id=seg, layer=layer, is_endo=layer != segments.EPI, is_lv=is_lv,
        territory=segments.territory_of_segments(segments_to_territory)[seg],
        area=graph.node_areas(verts, faces), thickness=thick, lv_height=height, proj_endo=proj,
        edges_tan=e_tan, len_tan=w_tan, edges_wall=e_wall, len_wall=w_wall,
        lap_eigvecs=graph.laplacian_eigvecs(len(verts), np.vstack([e_tan, e_wall]), g["laplacian_eigvecs"]),
        ref_dep=case.ref_dep, ref_rep=case.ref_rep, ref_beta=np.array(case.beta),
        ref_ecg=lead_matrix() @ case.ref_ecg[case.electrode_idx],
        thorax_verts=case.thorax[0], thorax_faces=case.thorax[1], electrode_idx=case.electrode_idx)
    H = lead_matrix() @ case.A_full[case.electrode_idx]
    return mesh, H, case.A_full


def save(cfg, mesh, H, A_full):
    g = cfg["geometry"]
    out = resolve(g["mesh_file"])
    out.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out, **mesh)
    np.save(resolve(g["H_file"]), H)
    np.save(resolve(g["A_file"]), A_full)


def load(cfg):
    g = cfg["geometry"]
    path = resolve(g["mesh_file"])
    if not path.exists():
        raise FileNotFoundError(f"Chưa có {path}. Chạy: python scripts/build_mesh.py")
    with np.load(path) as z:
        mesh = {k: z[k] for k in z.files}
    if len(mesh["verts"]) != g["n_nodes"]:
        raise ValueError(f"mesh.npz có {len(mesh['verts'])} nút, cấu hình ghi {g['n_nodes']}: dựng lại lưới")
    return mesh, np.load(resolve(g["H_file"]))


def default_configs():
    return (load_config("configs/data/simulation.yaml"),
            load_config("configs/data/datasets.yaml")["segments_to_territory"])
