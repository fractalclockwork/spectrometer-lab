"""Corner insert (DRAFT, 3D printable) for the CURRENT well block: the only part needed.

A small triangular bar taped into the well's rear corner with double-sided foam tape. Two wedge
nubs on its diagonal face touch the cuvette's rear edge, one at the foot and one at the top of the
window band; the foam tape on its two back faces is both the mount and the spring, pressing the
cuvette into the Al corner, on the beam datum (0.22 off). The cuvette stands on the Al floor
(beam 19.9 above its outside bottom, ~ the 20 mm Z-height standard). Two contact points only: the
cuvette is not over-constrained and tolerances are loose (foam takes 12.2-12.6 cuvettes).

Out of both window light paths: the bar is narrowed through the window band and the nubs ride the
cuvette's rear edge, which is outside both paths. The bracket's bend radius sits in the foam gap.

Print: PETG/ASA, black; lay it on one back face (STL ls55_corner_insert_print.stl is oriented so);
0.2 mm layers, 3-4 perimeters (it is mostly perimeter), no supports.
Frame: the well block's (origin at the Al outer corner, +X / +Y along the port faces, Z up).
"""
from __future__ import annotations

import math

from build123d import Box, Face, Part, Polygon, Pos, Rectangle, Rot, extrude

from parts import cuvette as cv
from parts import well_block as wb

SQ2 = math.sqrt(2)

# --- foam tape (mount + spring) -------------------------------------------------------------
FOAM_FREE_T = 1.25     # the lab's double-sided foam tape (soft foam, not VHB)
FOAM_INST = 0.80       # installed thickness with a 12.32 cuvette (36 % compression;
                       # 26 % at 12.20, 58 % at 12.60)
FOAM_W = 4.0
FOAM_H_LO, FOAM_H_HI = 4.0, 6.0

# --- insert --------------------------------------------------------------------------------
NUB_DEPTH, NUB_W = 1.0, 2.0       # width <= 2.8 keeps a nub on the cuvette edge out of both paths
NUB_FLAT, NUB_RAMP = 1.5, 2.5     # contact flat; lead-in ramp (~22 deg from vertical)
TRUNC = 1.0                       # back corner cut off
WIN_MARGIN = 0.5
BOTTOM = wb.FLOOR                 # rests on the Al floor ledge beside the floor cut-out
TOP = wb.H                        # flush with the block top

SEAT_Z = wb.FLOOR                 # cuvette stands on the Al floor
Z_HEIGHT = wb.BEAM_Z - SEAT_Z
W0, W1X, W1Y = wb.WALL, wb.AL_X, wb.AL_Y


def edge_sum() -> float:
    """Cuvette rear edge (12.32, pressed into the Al corner): line x + y = this."""
    return 2 * (W0 + cv.OUT_W)


def body_sum() -> float:
    return edge_sum() + NUB_DEPTH * SQ2


def _rect(x0: float, y0: float, x1: float, y1: float) -> Face:
    return Pos((x0 + x1) / 2, (y0 + y1) / 2) * Rectangle(x1 - x0, y1 - y0)


def back_faces() -> tuple[float, float]:
    return W1X - FOAM_INST, W1Y - FOAM_INST


def profiles() -> dict[str, Face]:
    xb, yb = back_faces()
    sb = body_sum()
    body = Polygon((xb, sb - xb), (xb, yb - TRUNC), (xb - TRUNC, yb), (sb - yb, yb), align=None)
    x_ok = wb.BEAM_X + wb.WIN_W / 2 + WIN_MARGIN
    y_ok = wb.BEAM_Y + wb.WIN_W / 2 + WIN_MARGIN
    band = body & _rect(x_ok, y_ok, W1X + 1, W1Y + 1)
    return {"body": body, "band": band}


def band_z() -> tuple[float, float]:
    return wb.BEAM_Z - wb.WIN_H / 2 - WIN_MARGIN, wb.BEAM_Z + wb.WIN_H / 2 + WIN_MARGIN


def _wedge(points: list[tuple[float, float]]) -> Part:
    """points = (depth toward the cuvette, z), CCW; extruded NUB_W across the diagonal, centred."""
    prism = extrude(Polygon(*points, align=None), amount=NUB_W / 2, both=True)
    c = body_sum() / 2
    return Pos(c, c, 0) * Rot(0, 0, 225) * Rot(90, 0, 0) * prism


def nubs() -> Part:
    d, f, r, e = NUB_DEPTH, NUB_FLAT, NUB_RAMP, 0.2
    z0 = SEAT_Z + 0.3                                   # at the cuvette foot
    lo = _wedge([(-e, z0), (d, z0), (d, z0 + f), (-e, z0 + f + r)])
    z1 = band_z()[1] - r                                # top of the window band, on the cuvette edge
    hi = _wedge([(-e, z1 - r), (d, z1), (d, z1 + f), (-e, z1 + f + r)])
    return lo + hi


def build_insert() -> Part:
    pr = profiles()
    zb0, zb1 = band_z()
    part = Pos(0, 0, BOTTOM) * extrude(pr["body"], zb0 - BOTTOM)
    part += Pos(0, 0, zb0) * extrude(pr["band"], zb1 - zb0)
    part += Pos(0, 0, zb1) * extrude(pr["body"], TOP - zb1)
    return part + nubs()


def pad_zones() -> dict[str, tuple[float, float]]:
    zb0, zb1 = band_z()
    lo0 = SEAT_Z + 0.3                                   # opposite the lower nub
    return {"lo": (lo0, min(lo0 + FOAM_H_LO, zb0)), "hi": (zb1 + 0.5, zb1 + 0.5 + FOAM_H_HI)}


def foam_pads() -> Part:
    xb, yb = back_faces()
    yc = ((body_sum() - xb) + (yb - TRUNC)) / 2
    xc = ((body_sum() - yb) + (xb - TRUNC)) / 2
    pads = None
    for z0, z1 in pad_zones().values():
        h, zc = z1 - z0, (z0 + z1) / 2
        a = Pos((xb + W1X) / 2, yc, zc) * Box(FOAM_INST, FOAM_W, h)
        b = Pos(xc, (yb + W1Y) / 2, zc) * Box(FOAM_W, FOAM_INST, h)
        pads = a + b if pads is None else pads + a + b
    return pads


def print_oriented() -> Part:
    """Laid on its +X back face (that face down on the bed), Z from 0."""
    p = Rot(0, 90, 0) * build_insert()            # +X -> -Z
    bb = p.bounding_box()
    return Pos(-bb.min.X, -bb.min.Y, -bb.min.Z) * p


def build() -> dict[str, Part]:
    return {"corner_insert": build_insert(), "corner_foam": foam_pads()}


def cuvette_seat() -> tuple[float, float, float]:
    return W0 + cv.OUT_W / 2, W0 + cv.OUT_W / 2, SEAT_Z


def report() -> dict[str, float]:
    pr = profiles()
    xb, yb = back_faces()
    return {
        "z_height": Z_HEIGHT,
        "section_body_mm2": pr["body"].area,
        "section_band_mm2": pr["band"].area,
        "back_face_width": (yb - TRUNC) - (body_sum() - xb),
        "insert_length": TOP - BOTTOM,
        "nub_ramp_angle_deg": math.degrees(math.atan(NUB_DEPTH / NUB_RAMP)),
        "nub_lo_flat_z": SEAT_Z + 0.3,
        "nub_hi_flat_z": band_z()[1] - NUB_RAMP,
        "foam_compression_pct_12.20": 100 * (1 - (FOAM_INST + (cv.OUT_W - 12.20)) / FOAM_FREE_T),
        "foam_compression_pct_12.32": 100 * (1 - FOAM_INST / FOAM_FREE_T),
        "foam_compression_pct_12.60": 100 * (1 - (FOAM_INST - (12.60 - cv.OUT_W)) / FOAM_FREE_T),
    }
