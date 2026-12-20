"""Laser-cut corner keeper (DRAFT) for the CURRENT well block.

Replaces the gaffer tape and the HDPE cup. Two flat black cast-acrylic laser-cut parts,
solvent-welded in one simple jig, a triangular corner insert, and one small hand-cut foam pad:

  BASE  5 mm acrylic  well outline                 sits on the Al floor -> cuvette bottom, Z-height ~15
  RIM   2 mm acrylic  well outline minus the        glued on BASE; locates the cuvette foot in the Al corner
                      foot pocket (open to Al walls)
  INSERT small triangular bar in the rear corner, full height (lower end in the floor cut-out),
        top flush; two wedge nubs on its diagonal face (one at the cuvette foot, one just above
        the window band) touch the cuvette's rear edge; lead-in ramps let the cuvette cam the
        insert back as it goes down. Narrowed through the window band, out of both light paths.
        Black Delrin: mill from a 6 mm square bar (or 3D print).
  FOAM  four pads of 1/8" double-sided foam tape (soft foam, not VHB), on the insert's two back
        faces, outside the window band: they mount the insert to the bracket legs AND act as the
        springs that press the cuvette into the Al corner; they take up all tolerances, incl. the
        bracket's bend radius.

Use: insert stays taped in place; lower the cuvette into the well (the wedges guide it), it
seats on BASE in the Al corner, on the beam datum (0.22 off).

Glue-up: JIG_BASE (6 mm acrylic, well-outline cutout): drop BASE in, RIM on top, weld.
Frame: the well block's (origin at the Al outer corner, +X / +Y along the port faces, Z up).
"""
from __future__ import annotations

import math

from build123d import Face, Part, Polygon, Pos, Rectangle, extrude

from parts import cuvette as cv
from parts import well_block as wb

# --- sheet thicknesses ----------------------------------------------------------------------
T_BASE, T_RIM, T_JIG_BASE = 5.0, 2.0, 6.0

CLR = 0.20             # part to well walls / bracket (laser tolerance)
POCKET = 12.55         # foot pocket in RIM, from the Al walls (cuvettes up to ~12.5); cut 12.4/12.5/12.6 and pick
# --- floating corner insert (rear corner) -----------------------------------------------------
# The bracket's inside corner is a bend (radius ~1, P IMG_8398) and the Al floor's rear corner is
# cut through to the bottom. The insert floats in that corner on foam: two hand-cut foam pads per
# height on its two back faces (against the bracket legs) push it along the diagonal; two small
# rigid nubs on its diagonal face, one below and one above the window band, touch the cuvette's
# rear edge and press it into the Al corner. The foam takes up cuvette and bracket tolerances; the
# bend radius sits in the foam gap and never touches the insert.
FOAM_FREE_T = 3.0      # 1/8" double-sided foam tape (soft PE/urethane foam, not VHB): spring + mount
FOAM_INST = 1.8        # installed thickness with a 12.32 cuvette (40 % compression)
FOAM_W = 4.0
FOAM_H_LO, FOAM_H_HI = 4.0, 6.0   # pads stay outside the window band (they sit beside the window paths)
NUB_DEPTH, NUB_W = 1.0, 2.0       # width <= 2.8 keeps a nub on the cuvette edge out of both light paths
NUB_FLAT = 1.5                    # contact flat (vertical) on each wedge
NUB_RAMP = 2.5                    # lead-in ramp height (~22 deg from vertical): cuvette cams the insert back
TRUNC = 1.0            # back corner of the insert cut off (clear of the bend in any case)
KEY_CLR = 0.8          # lower part to the floor cut-out (room to float)
WIN_MARGIN = 0.5
GRIP = 0.0             # insert is taped in place; top flush with the block
LOWER_BOTTOM = 0.3     # lower part stops short of the tray

SEAT_Z = wb.FLOOR + T_BASE                   # cuvette outside bottom
Z_HEIGHT = wb.BEAM_Z - SEAT_Z

W0, W1X, W1Y = wb.WALL, wb.AL_X, wb.AL_Y     # well: x in [W0, W1X], y in [W0, W1Y], rear chamfer
CH_SUM = wb.AL_X + wb.AL_Y - wb.CHAMFER       # chamfer line x + y (Al / bracket inner corner, P)


def _rect(x0: float, y0: float, x1: float, y1: float) -> Face:
    return Pos((x0 + x1) / 2, (y0 + y1) / 2) * Rectangle(x1 - x0, y1 - y0)


def _chamfered(x0: float, y0: float, x1: float, y1: float, s: float) -> Face:
    """Rectangle with the rear (+X+Y) corner cut on the line x + y = s."""
    return Polygon((x0, y0), (x1, y0), (x1, s - x1), (s - y1, y1), (x0, y1), align=None)


SQ2 = math.sqrt(2)


def edge_sum() -> float:
    """Cuvette rear edge (12.32 pressed into the Al corner): line x + y = this."""
    return 2 * (W0 + cv.OUT_W)


def body_sum() -> float:
    """Insert diagonal face, set back from the cuvette edge by the nub depth."""
    return edge_sum() + NUB_DEPTH * SQ2


def well_outline(clr: float = CLR) -> Face:
    """Well floor outline, cut back at the rear corner to clear the insert and its lower nub."""
    return _chamfered(W0 + clr, W0 + clr, W1X - clr, W1Y - clr, edge_sum() - clr * SQ2)


def base_profile() -> Face:
    return well_outline()


def rim_profile() -> Face:
    return well_outline() - _rect(W0 - 1, W0 - 1, W0 + POCKET, W0 + POCKET)


def jig_base_profile() -> Face:
    m = 10.0
    return _rect(W0 - m, W0 - m, W1X + m, W1Y + m) - well_outline(clr=0.0)


def _halfplane(s_line: float) -> Face:
    """Region x + y >= s_line (big triangle, CCW)."""
    return Polygon((s_line - 60, 60), (60, s_line - 60), (60, 60), align=None)


def insert_profiles() -> dict[str, Face]:
    xb, yb = W1X - FOAM_INST, W1Y - FOAM_INST          # back faces (foam between them and the bracket)
    sb = body_sum()
    body = Polygon((xb, sb - xb), (xb, yb - TRUNC), (xb - TRUNC, yb), (sb - yb, yb), align=None)
    x_ok = wb.BEAM_X + wb.WIN_W / 2 + WIN_MARGIN
    y_ok = wb.BEAM_Y + wb.WIN_W / 2 + WIN_MARGIN
    band = body & _rect(x_ok, y_ok, W1X + 1, W1Y + 1)
    lower = body & _halfplane(CH_SUM + KEY_CLR * SQ2)    # inside the floor cut-out
    return {"lower": lower, "body": body, "band": band}


def zones() -> dict[str, tuple[float, float]]:
    zb0 = wb.BEAM_Z - wb.WIN_H / 2 - WIN_MARGIN
    zb1 = wb.BEAM_Z + wb.WIN_H / 2 + WIN_MARGIN
    return {"lower": (LOWER_BOTTOM, wb.FLOOR), "body_lo": (wb.FLOOR, zb0), "band": (zb0, zb1),
            "body_hi": (zb1, wb.H + GRIP),
            "pad_lo": (zb0 - FOAM_H_LO, zb0), "pad_hi": (zb1 + 0.5, zb1 + 0.5 + FOAM_H_HI)}


def _wedge(points: list[tuple[float, float]]) -> Part:
    """Nub on the insert's diagonal face. points = (depth toward the cuvette, z), CCW in that plane;
    extruded NUB_W across the diagonal, centred on it."""
    from build123d import Rot
    prof = Polygon(*points, align=None)
    prism = extrude(prof, amount=NUB_W / 2, both=True)          # local X = depth, Y = z, Z = across
    c = body_sum() / 2
    return Pos(c, c, 0) * Rot(0, 0, 225) * Rot(90, 0, 0) * prism


def nubs() -> Part:
    """Wedge nubs: lower one has a flat at the cuvette foot and a lead-in ramp above; upper one has a
    lead-in ramp above, the flat, and a ramp below (easy removal). Both reach into the window band
    only on the cuvette edge, outside both light paths."""
    d, f, r, e = NUB_DEPTH, NUB_FLAT, NUB_RAMP, 0.2      # e: overlap into the insert body
    z0 = SEAT_Z + 0.3
    lo = _wedge([(-e, z0), (d, z0), (d, z0 + f), (-e, z0 + f + r)])
    z1 = zones()["band"][1] - r                       # flat just below the band top (on the cuvette edge,
                                                      # outside both light paths)
    hi = _wedge([(-e, z1 - r), (d, z1), (d, z1 + f), (-e, z1 + f + r)])
    return lo + hi


def insert() -> Part:
    pr, z = insert_profiles(), zones()

    def ex(face: Face, key: str) -> Part:
        z0, z1 = z[key]
        return Pos(0, 0, z0) * extrude(face, z1 - z0)

    part = ex(pr["lower"], "lower") + ex(pr["body"], "body_lo") + ex(pr["band"], "band") + ex(pr["body"], "body_hi")
    return part + nubs()


def foam_pads() -> Part:
    """Four pads as installed: two heights x two back faces, filling the gap to the bracket."""
    xb, yb = W1X - FOAM_INST, W1Y - FOAM_INST
    yc = ((body_sum() - xb) + (yb - TRUNC)) / 2         # middle of the +X back face
    xc = ((body_sum() - yb) + (xb - TRUNC)) / 2         # middle of the +Y back face
    from build123d import Box
    pads = None
    for key in ("pad_lo", "pad_hi"):
        z0, z1 = zones()[key]
        h, zc = z1 - z0, (z0 + z1) / 2
        a = Pos((xb + W1X) / 2, yc, zc) * Box(FOAM_INST, FOAM_W, h)
        b = Pos(xc, (yb + W1Y) / 2, zc) * Box(FOAM_W, FOAM_INST, h)
        pads = a + b if pads is None else pads + a + b
    return pads


def build() -> dict[str, Part]:
    return {
        "lc_base": Pos(0, 0, wb.FLOOR) * extrude(base_profile(), T_BASE),
        "lc_rim": Pos(0, 0, SEAT_Z) * extrude(rim_profile(), T_RIM),
        "lc_insert": insert(),
        "lc_foam": foam_pads(),
    }


def profiles() -> dict[str, Face]:
    """Laser-cut parts (foam is cut by hand). INSERT_* are the insert's sections, as a machining
    reference or for a glued stack."""
    pr = insert_profiles()
    out = {"BASE_5mm": base_profile(), "RIM_2mm": rim_profile(), "JIG_BASE_6mm": jig_base_profile()}
    out.update({f"INSERT_{k}": v for k, v in pr.items()})
    return out


def cuvette_seat() -> tuple[float, float, float]:
    return W0 + cv.OUT_W / 2, W0 + cv.OUT_W / 2, SEAT_Z


def report() -> dict[str, float]:
    pr, z = insert_profiles(), zones()
    return {
        "z_height": Z_HEIGHT,
        "rim_top_below_window": (wb.BEAM_Z - wb.WIN_H / 2) - (SEAT_Z + T_RIM),
        "foot_play_12.32": POCKET - cv.OUT_W,
        "insert_section_body_mm2": pr["body"].area,
        "insert_section_band_mm2": pr["band"].area,
        "insert_section_lower_mm2": pr["lower"].area,
        "nub_ramp_angle_deg": math.degrees(math.atan(NUB_DEPTH / NUB_RAMP)),
        "nub_lo_flat_z": SEAT_Z + 0.3,
        "nub_hi_flat_z": z["band"][1] - NUB_RAMP,
        "foam_compression_pct_12.32": 100 * (1 - FOAM_INST / FOAM_FREE_T),
        "foam_compression_pct_12.60": 100 * (1 - (FOAM_INST - (12.60 - cv.OUT_W)) / FOAM_FREE_T),
        "foam_compression_pct_12.20": 100 * (1 - (FOAM_INST + (cv.OUT_W - 12.20)) / FOAM_FREE_T),
    }
