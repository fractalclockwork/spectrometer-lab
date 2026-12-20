"""Build all parts, run geometry checks, export STEP/STL and SVG views to out/.

    uv run python build.py
"""
from __future__ import annotations

import math
from pathlib import Path

from build123d import Compound, ExportSVG, LineType, Unit, export_step, export_stl

import assembly
from parts import compact_holder as ch, corner_insert as ci, corner_keeper as ck, lasercut_keeper as lk, cuvette, cuvette_socket as sock, factory_block as fb, four_window_holder as fw, tray, well_block as wb

OUT = Path(__file__).parent / "out"


def check(cond: bool, msg: str) -> None:
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        raise SystemExit(1)


def close(a: float, b: float, tol: float = 0.05) -> bool:
    return abs(a - b) <= tol


def checks(parts: dict) -> None:
    for name, p in parts.items():
        check(p.is_valid and p.volume > 0, f"{name}: valid solid, volume {p.volume:.0f} mm^3")

    al = wb.al_body().bounding_box()
    check(close(al.size.X, wb.AL_X) and close(al.size.Y, wb.AL_Y) and close(al.size.Z, wb.H),
          f"Al body {al.size.X:.2f} x {al.size.Y:.2f} x {al.size.Z:.2f}")
    blk = (wb.al_body() + wb.bracket()).bounding_box()
    check(abs(blk.size.X - 29.25) < 0.6 and abs(blk.size.Y - 29.39) < 0.6,
          f"block envelope {blk.size.X:.2f} x {blk.size.Y:.2f} (measured 29.25 / 29.39)")
    (h1x, h1y), (h2x, h2y) = wb.MOUNT_HOLES
    check(close(math.hypot(h1x - h2x, h1y - h2y), 20.0), "mount holes 20.00 C-C")
    check(close(wb.BEAM_Z - wb.PORT_D / 2, 23.51) and close(wb.H - wb.BEAM_Z - wb.PORT_D / 2, 18.13),
          "port 23.51 / 18.13 from bottom / top")
    check(abs((wb.WIN_H / 2 + 15.01) - wb.BEAM_Z) < 0.1, "bracket window centred on beam height")
    cb = cuvette.build().bounding_box()
    check(close(cb.size.X, 12.32) and close(cb.size.Z, 45.01), "cuvette 12.32 x 45.01")
    t = tray.build(with_studs=False).bounding_box()
    check(close(t.size.X, 150) and close(t.size.Y, 76.78), f"tray {t.size.X:.2f} x {t.size.Y:.2f}")

    # assembly: no interference between block and cuvette, beam datum
    cuv = parts["cuvette"]
    for other in ("well_block_al", "well_block_bracket"):
        v = sum(s.volume for s in parts[other].intersect(cuv).solids()) if parts[other].intersect(cuv) else 0.0
        check(v < 1e-3, f"cuvette does not intersect {other} ({v:.3f} mm^3)")
    check(close(wb.BEAM_Z, wb.H - 18.13 - wb.PORT_D / 2, 0.02), "beam height agrees from bottom and top readings")
    check(close(wb.BEAM_X + wb.PORT_D / 2 + 9.22, 29.40, 0.1) and close(wb.BEAM_Y + wb.PORT_D / 2 + 9.01, 29.39, 0.1),
          "port centres close on the face widths (29.40 / 29.39)")
    c, cc = assembly.beam_centre(), assembly.cuvette_centre()
    print(f"DATUM beam (port-axis crossing), block frame: {wb.BEAM_X:.2f} / {wb.BEAM_Y:.2f} from the Al outer faces, "
          f"Z={wb.BEAM_Z:.2f} above the bottom")
    print(f"DATUM beam, tray frame: X={c.X:.2f} Y={c.Y:.2f} Z={c.Z:.2f} above tray top")
    print(f"INFO  current cuvette centre is {((cc - c).length):.2f} mm off the beam datum")
    print(f"DATUM beam above Al floor: {wb.BEAM_Z - wb.FLOOR:.2f}; "
          f"above cuvette inside base: {wb.BEAM_Z - wb.FLOOR - cuvette.INNER_BASE_Z:.2f} (factory 13.5)")


def socket_checks(parts: dict) -> None:
    s = parts["cuvette_socket"]
    check(s.is_valid and s.volume > 0, f"cuvette_socket: valid solid, volume {s.volume:.0f} mm^3")
    inter = s.intersect(parts["cuvette"])
    v = sum(x.volume for x in inter.solids()) if inter else 0.0
    check(v < 1e-3, f"cuvette fits the socket pocket ({v:.3f} mm^3 overlap)")
    check(close(wb.BEAM_Z - sock.FLOOR_Z - cuvette.INNER_BASE_Z, 13.5), "beam 13.5 above cuvette inside base")
    check(sock.RELIEF_D >= sock.TOOL_D, f"corner relief Ø{sock.RELIEF_D} >= tool Ø{sock.TOOL_D}")
    check(sock.M4_DEPTH < sock.FLOOR_Z - 1.0, "M4 holes blind, >=1 mm below the pocket floor")
    win_top = wb.BEAM_Z + sock.WIN_H / 2 - sock.FLOOR_Z - cuvette.BOTTOM
    check(win_top < cuvette.WINDOW_Z0 + cuvette.WINDOW_H, "socket window stays inside the cuvette's polished band")
    for k, val in sock.report().items():
        print(f"INFO  socket {k}: {val:.2f}")


def factory_checks(parts: dict) -> None:
    cuv = parts["cuvette"]
    for n in [k for k in parts if k.startswith("factory_")]:
        p = parts[n]
        check(p.is_valid and p.volume > 0, f"{n}: valid solid, volume {p.volume:.0f} mm^3")
        inter = p.intersect(cuv)
        v = sum(x.volume for x in inter.solids()) if inter else 0.0
        check(v < 1e-3, f"cuvette clear of {n} ({v:.3f} mm^3)")
    check(close(wb.BEAM_Z - fb.SEAT_Z, 13.5), "factory: beam 13.5 above cuvette base (p. 51)")
    gap = (fb.BEAM_X + fb.CUV / 2 + fb.WELL_CLEAR + fb.BAR_T) - fb.S
    check(gap < -2.0, f"factory: rear wall >= 2 mm behind the pressure bar ({-gap:.2f})")


def four_window_checks(parts: dict) -> None:
    h = parts["four_window_holder"]
    check(h.is_valid and h.volume > 0, f"four_window_holder: valid solid, volume {h.volume:.0f} mm^3")
    inter = h.intersect(parts["cuvette"])
    v = sum(x.volume for x in inter.solids()) if inter else 0.0
    check(v < 1e-3, f"cuvette fits the 4-window pocket ({v:.3f} mm^3 overlap)")
    check(close(wb.BEAM_Z - fw.FLOOR_Z, fw.Z_HEIGHT), f"beam {fw.Z_HEIGHT} above cuvette outside bottom (Z-height)")
    check(fw.RELIEF_D >= fw.TOOL_D and fw.WIN_R >= fw.TOOL_D / 2, "corner reliefs and window radii fit the 1/8\" cutter")
    check(fw.M4_DEPTH < fw.FLOOR_Z - 1.0, "M4 holes blind, >=1 mm below the pocket floor")
    r = fw.report()
    lo, hi = cuvette.WINDOW_Z0, cuvette.WINDOW_Z0 + cuvette.WINDOW_H
    check(lo < r["window_bottom_above_floor"] and r["window_bottom_above_floor"] + fw.WIN_H < hi,
          "all four windows inside the cuvette's polished band")
    check(fw.WIN_H >= 9.0 + 2.0, "window taller than the 9 mm beam image with margin")
    check(r["plunger_below_window"] > 1.0, "plunger holes clear of the windows")
    check(r["rear_wall"] > 5.0, f"rear wall {r['rear_wall']:.2f} > 5 mm")
    for k, val in r.items():
        print(f"INFO  4-window {k}: {val:.2f}")


def _overlap(a, b) -> float:
    inter = a.intersect(b)
    return sum(x.volume for x in inter.solids()) if inter else 0.0


def keeper_checks(parts: dict) -> None:
    cuv = parts["cuvette"]
    for n in ("keeper_base", "keeper_top"):
        p = parts[n]
        check(p.is_valid and len(p.solids()) == 1, f"{n}: one valid solid, volume {p.volume:.0f} mm^3")
        for other in ("well_block_al", "well_block_bracket"):
            check(_overlap(p, parts[other]) < 1e-3, f"{n} clear of {other}")
        # only the finger bumps may touch the cuvette (preload)
        bump_vol = 2 * ck.BUMP_W * (cuvette.OUT_W - ck.BUMP_TIP)
        band = (ck.WIN_BOT - ck.BAND_GAP - ck.SEAT_Z) if n == "keeper_base" else (wb.H - ck.WIN_TOP - ck.BAND_GAP)
        v = _overlap(p, cuv)
        check(v <= bump_vol * band * 1.01, f"{n}: only the bumps press the cuvette ({v:.2f} mm^3 preload overlap)")
    check(_overlap(cuv, parts["well_block_al"]) < 1e-3, "cuvette clear of the Al body")
    check(close(wb.BEAM_Z - ck.SEAT_Z, ck.Z_HEIGHT), f"beam {ck.Z_HEIGHT} above cuvette outside bottom")
    check(ck.WIN_BOT - ck.BAND_GAP > ck.SEAT_Z and ck.WIN_TOP + ck.BAND_GAP < wb.H, "keeper stays out of the window band")
    r = ck.report()
    check(r["cuvette_off_beam"] < 0.3, f"cuvette in the Al corner is on the beam ({r['cuvette_off_beam']:.2f})")
    for k, val in r.items():
        print(f"INFO  keeper {k}: {val:.2f}")


def window_paths():
    """Light paths (block frame): each bracket window extruded from the bracket to the cuvette face."""
    from build123d import Box, Pos
    zc = wb.BEAM_Z
    px = Pos((wb.WALL + cuvette.OUT_W + wb.AL_X) / 2, wb.BEAM_Y, zc) * Box(wb.AL_X - wb.WALL - cuvette.OUT_W, wb.WIN_W, wb.WIN_H)
    py = Pos(wb.BEAM_X, (wb.WALL + cuvette.OUT_W + wb.AL_Y) / 2, zc) * Box(wb.WIN_W, wb.AL_Y - wb.WALL - cuvette.OUT_W, wb.WIN_H)
    return px + py


def carrier_checks(parts: dict) -> None:
    c, cuv = ck.carrier(), parts["cuvette"]
    check(c.is_valid and len(c.solids()) == 1, f"carrier: one valid solid, volume {c.volume:.0f} mm^3")
    for other in ("well_block_al", "well_block_bracket"):
        check(_overlap(parts["carrier"], parts[other]) < 1e-3, f"carrier clear of {other}")
    bands = (ck.WIN_BOT - ck.BAND_GAP - ck.SEAT_Z) + ck.M_TOP_FINGER_H
    v = _overlap(parts["carrier"], cuv)
    check(v <= 2 * ck.BUMP_W * (cuvette.OUT_W - ck.BUMP_TIP) * bands * 1.01,
          f"carrier: only the finger bumps press the cuvette ({v:.2f} mm^3 preload)")
    check(_overlap(c, window_paths()) < 1e-3, "carrier stays out of both window light paths")
    r = ck.carrier_report()
    check(r["column_section_mm2"] > 3.0, f"corner column section {r['column_section_mm2']:.1f} mm^2 (thin: print solid)")
    for k, val in r.items():
        print(f"INFO  carrier {k}: {val:.2f}")


def lasercut_checks(parts: dict) -> None:
    cuv = parts["cuvette"]
    names = [n for n in parts if n.startswith("lc_")]
    for n in names:
        p = parts[n]
        want = {"lc_rim": 2, "lc_foam": 4}.get(n, 1)   # rim = two legs; foam = four pads
        check(p.is_valid and len(p.solids()) == want, f"{n}: {want} valid solid(s)")
        for other in ("well_block_al", "well_block_bracket"):
            check(_overlap(p, parts[other]) < 1e-3, f"{n} clear of {other}")
        v = _overlap(p, cuv)
        check(v < 1e-3, f"{n}: clear of the cuvette ({v:.3f} mm^3)")
    from build123d import Pos as _P
    wp = assembly.block_location() * window_paths()
    for n in names:
        check(_overlap(parts[n], wp) < 1e-3, f"{n} out of the window light paths")
    r = lk.report()
    check(r["rim_top_below_window"] > 0.2, "base stack stays below the window band")
    check(20 < r["foam_compression_pct_12.20"] and r["foam_compression_pct_12.60"] < 60,
          f"foam compression {r['foam_compression_pct_12.20']:.0f}-{r['foam_compression_pct_12.60']:.0f} % for 12.20-12.60 cuvettes")
    check(r["insert_section_band_mm2"] > 8, f"insert section in the window band {r['insert_section_band_mm2']:.1f} mm^2")
    for k, val in r.items():
        print(f"INFO  lasercut {k}: {val:.3f}")


def insert_checks(parts: dict) -> None:
    cuv = parts["cuvette"]
    wp = assembly.block_location() * window_paths()
    for n, want in (("corner_insert", 1), ("corner_foam", 4)):
        p = parts[n]
        check(p.is_valid and len(p.solids()) == want, f"{n}: {want} valid solid(s)")
        for other in ("well_block_al", "well_block_bracket", "cuvette"):
            check(_overlap(p, parts[other]) < 1e-3, f"{n} clear of {other}")
        check(_overlap(p, wp) < 1e-3, f"{n} out of the window light paths")
    check(parts["corner_insert"].distance_to(cuv) < 1e-3, "insert wedges touch the cuvette's rear edge")
    check(_overlap(cuv, parts["well_block_al"]) < 1e-3, "cuvette clear of the Al body (stands on the floor)")
    r = ci.report()
    check(r["section_band_mm2"] > 8 and r["back_face_width"] > FOAM_MIN_W, f"printable: band section {r['section_band_mm2']:.1f} mm^2, back face {r['back_face_width']:.1f} mm")
    check(20 < r["foam_compression_pct_12.20"] and r["foam_compression_pct_12.60"] < 60, "foam 20-60 % over 12.2-12.6 cuvettes")
    for k, val in r.items():
        print(f"INFO  insert {k}: {val:.2f}")


FOAM_MIN_W = 4.0


def export_dxf_profiles() -> None:
    from build123d import ExportDXF
    d = OUT / "lasercut"
    d.mkdir(exist_ok=True)
    for name, face in lk.profiles().items():
        exp = ExportDXF(unit=Unit.MM)
        exp.add_layer("cut")
        exp.add_shape(face, layer="cut")
        exp.write(str(d / f"ls55_keeper_{name}.dxf"))
        svg = ExportSVG(unit=Unit.MM, line_weight=0.1)
        svg.add_shape(face)
        svg.write(str(d / f"ls55_keeper_{name}.svg"))
    print("DXF  laser-cut profiles ->", d)


def compact_checks(parts: dict) -> None:
    h, sp, cuv = parts["compact_holder"], parts["compact_spring"], parts["cuvette"]
    for n in ("compact_holder", "compact_spring"):
        check(parts[n].is_valid and parts[n].volume > 0, f"{n}: valid solid, volume {parts[n].volume:.1f} mm^3")
    for a, b, msg in ((h, cuv, "cuvette fits the compact pocket"), (sp, cuv, "spring clear of the cuvette"),
                      (sp, h, "spring clear of the block")):
        inter = a.intersect(b)
        v = sum(x.volume for x in inter.solids()) if inter else 0.0
        check(v < 1e-3, f"{msg} ({v:.3f} mm^3 overlap)")
    check(close(wb.BEAM_Z - ch.FLOOR_Z, ch.Z_HEIGHT), f"beam {ch.Z_HEIGHT} above cuvette outside bottom")
    check(ch.RELIEF_D >= ch.TOOL_D and ch.SLOT_W / 2 >= ch.TOOL_D / 2, "reliefs and slot ends fit the 1/8\" cutter")
    check(ch.M4_DEPTH < ch.FLOOR_Z - 1.0, "M4 holes blind, >=1 mm below the pocket floor")
    r = ch.report()
    lo, hi = cuvette.WINDOW_Z0, cuvette.WINDOW_Z0 + cuvette.WINDOW_H
    check(lo < r["slot_bottom_above_floor"] and r["slot_bottom_above_floor"] + ch.SLOT_L < hi,
          "slots inside the cuvette's polished band")
    check(r["slot_top_below_top"] > 2.0 and r["wall_at_rear_chamfer"] > 1.5 and r["screw_to_relief"] > 1.5,
          "minimum walls: slot top, rear chamfer, spring screw")
    check(r["cuvette_off_beam"] < 0.2, f"cuvette centred on the beam ({r['cuvette_off_beam']:.2f})")
    for k, val in r.items():
        print(f"INFO  compact {k}: {val:.2f}")


def svg_views(name: str, shape, scale_note: str = "") -> None:
    views = {"top": ((0, 0, 100), (0, 1, 0)), "front": ((0, -100, 0), (0, 0, 1)),
             "right": ((100, 0, 0), (0, 0, 1)), "iso": ((100, -100, 80), (0, 0, 1))}
    for vname, (origin, up) in views.items():
        c = shape.bounding_box().center()
        vis, hid = shape.project_to_viewport(tuple(c + __import__("build123d").Vector(*origin) * 3), up, tuple(c))
        svg = ExportSVG(unit=Unit.MM, line_weight=0.25)
        svg.add_layer("hidden", line_color=(160, 160, 160), line_type=LineType.ISO_DASH)
        svg.add_shape(vis)
        svg.add_shape(hid, layer="hidden")
        svg.write(str(OUT / f"{name}_{vname}.svg"))


def main() -> None:
    OUT.mkdir(exist_ok=True)
    parts = assembly.build()
    checks(parts)

    singles = {
        "ls55_tray": tray.build(),
        "ls55_well_block": wb.al_body() + wb.bracket(),
        "cuvette_12x45": cuvette.build(),
        "ls55_cuvette_socket": sock.build(),
        "ls55_four_window_holder": fw.build(),
        "ls55_compact_holder": ch.build(),
        "ls55_keeper_base": ck.base(),
        "ls55_keeper_top": ck.top(),
        "ls55_carrier": ck.carrier(),
    }
    for name, p in singles.items():
        export_step(p, str(OUT / f"{name}.step"))
        export_stl(p, str(OUT / f"{name}.stl"))
    fparts = assembly.build("factory")
    factory_checks(fparts)
    export_step(assembly.as_compound(fparts, "ls55_factory_L2250140_draft"),
                str(OUT / "ls55_factory_L2250140_draft.step"))
    sparts = assembly.build("socket")
    socket_checks(sparts)
    asm = assembly.as_compound(parts)
    export_step(asm, str(OUT / "ls55_reference_assembly.step"))
    export_stl(asm, str(OUT / "ls55_reference_assembly.stl"))
    export_step(assembly.as_compound(sparts, "ls55_socket_assembly"), str(OUT / "ls55_socket_assembly.step"))
    wparts = assembly.build("4window")
    four_window_checks(wparts)
    export_step(assembly.as_compound(wparts, "ls55_four_window_assembly"), str(OUT / "ls55_four_window_assembly.step"))
    kparts = assembly.build("keeper")
    keeper_checks(kparts)
    export_step(assembly.as_compound(kparts, "ls55_keeper_assembly"), str(OUT / "ls55_keeper_assembly.step"))
    svg_views("ls55_keeper_base", singles["ls55_keeper_base"])
    svg_views("ls55_keeper_top", singles["ls55_keeper_top"])
    rparts = assembly.build("carrier")
    carrier_checks(rparts)
    export_step(assembly.as_compound(rparts, "ls55_carrier_assembly"), str(OUT / "ls55_carrier_assembly.step"))
    svg_views("ls55_carrier", singles["ls55_carrier"])
    iparts = assembly.build("insert")
    insert_checks(iparts)
    export_step(ci.build_insert(), str(OUT / "ls55_corner_insert.step"))
    export_stl(ci.print_oriented(), str(OUT / "ls55_corner_insert_print.stl"))
    export_step(assembly.as_compound(iparts, "ls55_corner_insert_assembly"), str(OUT / "ls55_corner_insert_assembly.step"))
    lparts = assembly.build("lasercut")
    lasercut_checks(lparts)
    export_step(assembly.as_compound(lparts, "ls55_lasercut_keeper_assembly"),
                str(OUT / "ls55_lasercut_keeper_assembly.step"))
    export_dxf_profiles()
    cparts = assembly.build("compact")
    compact_checks(cparts)
    export_step(assembly.as_compound(cparts, "ls55_compact_assembly"), str(OUT / "ls55_compact_assembly.step"))
    svg_views("ls55_compact_holder", singles["ls55_compact_holder"])
    svg_views("ls55_four_window_holder", singles["ls55_four_window_holder"])
    svg_views("ls55_cuvette_socket", singles["ls55_cuvette_socket"])
    svg_views("ls55_well_block", singles["ls55_well_block"])
    svg_views("ls55_reference_assembly", Compound(list(parts.values())))
    print("EXPORT OK ->", OUT)


if __name__ == "__main__":
    main()
