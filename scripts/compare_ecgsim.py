"""Kiểm tra các ca xuất từ giao diện ECGsim rồi so với M0. Không có tham số: chạy mọi thư mục trong data/raw/ecgsim/validation.

Mỗi ca được xem hai việc: thao tác trong ECGsim có đúng bảng configs/data/ecgsim_cases.yaml không, và ECG của M0 có khớp không.
Ví dụ một ca: python scripts/compare_ecgsim.py 10
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from epgnet.block_a_data.m0_simulation.simulate import Simulator
from epgnet.block_a_data.m0_simulation.validate import check_export, compare_ecgsim_export
from epgnet.block_c_physics.m7_forward.leads import LEADS
from epgnet.block_c_physics.mesh import build
from epgnet.config import load_config, resolve

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    table = load_config("configs/data/ecgsim_cases.yaml")
    root = resolve("data/raw/ecgsim/validation")
    folders = sorted(p.parents[1] for p in root.glob("*/*/ecgs/standard_12.adaptECG"))
    if sys.argv[1:]:
        folders = [f for f in folders if f.parent.name.startswith(tuple(sys.argv[1:]))]
        if not folders:
            print(f"Chưa thấy ca nào tên bắt đầu bằng {', '.join(sys.argv[1:])} trong {root}")
            sys.exit(1)
    cfg, _ = build.default_configs()
    sim = Simulator(*build.load(cfg), cfg)
    passed, redo = 0, []
    for folder in folders:
        name = folder.parent.name
        print(f"\n{name}")
        if name not in table["cases"]:
            print("  Tên thư mục không có trong bảng 20 ca, bỏ qua bước kiểm tra thao tác")
        else:
            info, problems = check_export(sim.mesh, folder, table["cases"][name], table["points"])
            if problems:
                redo.append(name)
                print("  Thao tác: CẦN LÀM LẠI")
                for p in problems:
                    print(f"    - {p}")
                continue
            extra = f" (tâm sẹo lệch {info['off_mm']:.0f} mm, bán kính {info['radius_mm']:.0f} mm)" if "off_mm" in info else ""
            print(f"  Thao tác: đúng{extra}")
            if "lv_pct" in info:
                print(f"  Sẹo chiếm {info['lv_pct']:.1f}% thất trái khi tính cả phần nhạt dần, "
                      f"vùng sẹo nặng (s ≥ 0,5) chiếm {info['lv_pct_half']:.1f}%")
            if table["cases"][name].get("wall") == "endo" and info.get("spill_pct", 0) > 0.05:
                print(f"  Vòng chọn đi qua mép đáy tim: {info['spill_pct']:.1f}% lượng sẹo nằm ngoài mặt trong thất trái (không phải lỗi, M0 dùng đúng vùng này)")
        out = compare_ecgsim_export(sim, folder)
        ok = out["r"].min() >= 0.98
        passed += ok
        worst = LEADS[int(out["r"].argmin())]
        print(f"  So với M0: {'đạt' if ok else 'KHÔNG ĐẠT'} (r thấp nhất {out['r'].min():.4f} ở {worst})")
        print(f"    Nút có s ≥ 0,5: {out['n_scar']}, khử cực kéo dài {out['qrs_ms']:.0f} ms, "
              f"H lệch {out['h_max_diff']:.0e}, TMP lệch RMSE {out['tmp_rmse_mv']:.1f} mV")
        print("    r theo chuyển đạo: " + "  ".join(f"{k} {r:.3f}" for k, r in zip(LEADS, out["r"])))
        print(f"    Sai số biên độ {out['error_pct']:.1f}% tính chung 12 chuyển đạo (lớn nhất {out['rmse_uv'].max():.0f} µV RMS "
              f"ở {LEADS[int(out['rmse_uv'].argmax())]}). Nếu bỏ hai bước ECGsim làm khi xuất "
              f"(QĐ-007): r thấp nhất {out['r_plain'].min():.4f} ở {LEADS[int(out['r_plain'].argmin())]}")
        g = out["stt_gain"]
        print(f"    ECG ECGsim xuất / (nguồn × H của chính ECGsim), đoạn ST-T: {g.min():.3f}–{g.max():.3f}")
    print(f"\nĐạt r ≥ 0,98 ở cả 12 chuyển đạo: {passed}/{len(folders)} ca")
    if redo:
        print("Cần làm lại: " + ", ".join(redo))
    if not sys.argv[1:]:
        have = {f.parent.name for f in folders}
        missing = [n for n in table["cases"] if n not in have]
        print(f"Đã xuất {len(table['cases']) - len(missing)}/{len(table['cases'])} ca. Còn thiếu: {', '.join(missing) or 'không'}")
