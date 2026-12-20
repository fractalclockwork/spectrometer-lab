"""Fit gauges for the corner insert: the same insert at three installed foam-tape thicknesses.

The wedges stay where they touch the cuvette; only the back faces move (closer to or further from
the bracket). Print all three, tape each in, keep the one that seats the cuvette with light
resistance, and set FOAM_INST in parts/corner_insert.py to its value.

    uv run python gauges.py        # -> out/gauges/*.stl (+ one plate with all three)
"""
from __future__ import annotations

from pathlib import Path

from build123d import Compound, Pos, Rot, Text, export_stl, extrude

from parts import corner_insert as ci
from parts import cuvette as cv

OUT = Path(__file__).parent / "out" / "gauges"
VALUES = (0.6, 0.8, 1.0)          # installed tape thickness, mm (tape is 1.25 free)
TEXT_SIZE, TEXT_DEPTH = 3.0, 0.4
PLATE_GAP = 6.0


def gauge(value: float):
    """Insert built with FOAM_INST = value, label engraved on its +Y back face (mid-height,
    between the tape pads), in the block frame."""
    old = ci.FOAM_INST
    ci.FOAM_INST = value
    try:
        part = ci.build_insert()
        xb, yb = ci.back_faces()
        x_lo = max(ci.wb.BEAM_X + ci.wb.WIN_W / 2 + ci.WIN_MARGIN, ci.body_sum() - yb)
        xc = (x_lo + xb - ci.TRUNC) / 2
        zc = ci.wb.BEAM_Z
        label = extrude(Text(f"{value:.1f}", font_size=TEXT_SIZE), amount=TEXT_DEPTH + 0.05)
        # text plane -> XZ (normal +Y, readable from +Y), reading along +Z
        label = Rot(-90, 0, 0) * Rot(0, 0, -90) * label
        part -= Pos(xc, yb - TEXT_DEPTH, zc) * label
        compression = {w: 100 * (1 - (value + (cv.OUT_W - w)) / ci.FOAM_FREE_T) for w in (12.20, 12.32, 12.60)}
        return part, compression
    finally:
        ci.FOAM_INST = old


def print_oriented(part):
    p = Rot(0, 90, 0) * part                       # +X back face down on the bed
    bb = p.bounding_box()
    return Pos(-bb.min.X, -bb.min.Y, -bb.min.Z) * p


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    plate = []
    for i, v in enumerate(VALUES):
        part, comp = gauge(v)
        assert part.is_valid and len(part.solids()) == 1, v
        p = print_oriented(part)
        name = f"ls55_corner_insert_gauge_{v:.1f}mm_print.stl"
        export_stl(p, str(OUT / name))
        bb = p.bounding_box()
        plate.append(Pos(0, i * (bb.size.Y + PLATE_GAP), 0) * p)
        print(f"gauge {v:.1f} mm: {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f}  "
              f"tape compression 12.20/12.32/12.60: " + " / ".join(f"{c:.0f}%" for c in comp.values())
              + f"  -> {name}")
    export_stl(Compound(plate), str(OUT / "ls55_corner_insert_gauges_plate_print.stl"))
    print("plate ->", OUT / "ls55_corner_insert_gauges_plate_print.stl")


if __name__ == "__main__":
    main()
