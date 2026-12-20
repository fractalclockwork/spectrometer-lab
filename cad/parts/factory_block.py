"""PerkinElmer L2250140 single-position cellholder block (DRAFT, from the User's Guide only).

Evidence (cad/reference/factory_L2250140/README.md):
- Fig. 17 (p. 38): black block on the same formed tray, corner toward the door, vertical grooves
  on the faces, two brass water nipples on top. Size scaled from a 268 px photo against the
  150 mm tray: ~26–30 mm square, ~40–48 mm tall (P, ±15 %).
- p. 56: Delrin base (thermal isolation from the baseplate; the cuvette stands on it) and a Delrin
  pressure bar that presses the cuvette into the mirrored corner.
- p. 55: return mirror (excitation, 2nd pass) + emission mirror; ~2.5x signal together.
- p. 51: beam 9 mm high, centre 13.5 mm from the base of the cuvette.

Everything else is assumed (?). Frame and beam datum are the current well block's: origin at the
front (door) corner, front faces X=0 / Y=0, rear (instrument) faces X=S / Y=S, Z up from the tray.
The beam is the instrument's, so the cuvette centre is put on the measured beam datum.
"""
from __future__ import annotations

from build123d import Box, Cylinder, Part, Polygon, Pos, Rot, extrude

from parts import cuvette as cv
from parts import well_block as wb

S = 28.0              # P: block side (Fig. 17: 26–30; Fig. 24 vs our block: ~0.94 x 29.3 = 27.5)
H = 46.0              # P: metal-body top above the tray (photo 40–48), excluding nipples
BEAM_X, BEAM_Y, BEAM_Z = wb.BEAM_X, wb.BEAM_Y, wb.BEAM_Z   # instrument beam (measured datum)

# cuvette seat: beam 13.5 above the cuvette's (outside) base, per the p. 51 wording
SEAT_Z = BEAM_Z - 13.5          # 13.97 = top of the Delrin base
BASE_H = SEAT_Z                 # ? Delrin base spans tray -> seat

CUV = 12.5                      # nominal cuvette the holder accepts
WELL_CLEAR = 0.15               # ? per side toward the pressure bar
FRONT_WALL_X = BEAM_X - CUV / 2   # cuvette pressed into the front corner -> 9.98 / 10.18
FRONT_WALL_Y = BEAM_Y - CUV / 2
BAR_T = 2.5                     # ? pressure-bar thickness (Delrin)

WIN_W, WIN_H = 8.0, 12.0        # ? rear windows (beam is 9 mm high)
MIRROR_D, MIRROR_T = 10.0, 2.0  # ? mirrors in the two front walls, facing the cuvette
NIPPLE_D, NIPPLE_H = 4.0, 10.0  # P brass hose barbs on top
WATER_D = 4.0                   # ? vertical water bores in the front walls
WATER_POS = ((5.0, 22.0), (22.0, 5.0))   # ? under the nipples
MOUNT_HOLES = wb.MOUNT_HOLES    # ? assumed same 2 x M4 pattern as the current block


def _well_box():
    x0, y0 = FRONT_WALL_X, FRONT_WALL_Y
    x1 = BEAM_X + CUV / 2 + WELL_CLEAR + BAR_T
    y1 = BEAM_Y + CUV / 2 + WELL_CLEAR + BAR_T
    return x0, y0, x1, y1


def metal_body() -> Part:
    h = H - BASE_H
    body = Pos(S / 2, S / 2, BASE_H + h / 2) * Box(S, S, h)
    x0, y0, x1, y1 = _well_box()
    body -= Pos((x0 + x1) / 2, (y0 + y1) / 2, BASE_H + h / 2 + 0.5) * Box(x1 - x0, y1 - y0, h + 1)
    # rear windows (excitation in through the +Y face, emission out through the +X face)
    body -= Pos((x1 + S) / 2, BEAM_Y, BEAM_Z) * Box(S - x1 + 1, WIN_W, WIN_H)
    body -= Pos(BEAM_X, (y1 + S) / 2, BEAM_Z) * Box(WIN_W, S - y1 + 1, WIN_H)
    # mirror recesses in the front walls, on the beam
    body -= Pos(x0 - MIRROR_T / 2, BEAM_Y, BEAM_Z) * Rot(0, 90, 0) * Cylinder(MIRROR_D / 2, MIRROR_T)
    body -= Pos(BEAM_X, y0 - MIRROR_T / 2, BEAM_Z) * Rot(90, 0, 0) * Cylinder(MIRROR_D / 2, MIRROR_T)
    for x, y in WATER_POS:
        body -= Pos(x, y, BASE_H + 3 + (h - 3) / 2 + 0.5) * Cylinder(WATER_D / 2, h - 3 + 1)
    # the internal water path joining the bores is unknown; not modelled
    return body


def delrin_base() -> Part:
    base = Pos(S / 2, S / 2, BASE_H / 2) * Box(S, S, BASE_H)
    for x, y in MOUNT_HOLES:
        base -= Pos(x, y, 4) * Cylinder(3.3 / 2, 8)
    return base


def pressure_bar() -> Part:
    """Delrin bar in the rear corner, 45° face bearing on the cuvette's rear corner edge."""
    cx, cy = BEAM_X + CUV / 2, BEAM_Y + CUV / 2   # cuvette rear corner
    _, _, x1, y1 = _well_box()
    tri = Polygon((cx - 3 + WELL_CLEAR, y1), (x1, y1), (x1, cy - 3 + WELL_CLEAR), align=None)
    h = H - BASE_H - 6
    return Pos(0, 0, BASE_H + 3) * extrude(tri, amount=h)


def mirrors() -> Part:
    x0, y0, _, _ = _well_box()
    m = Pos(x0 - MIRROR_T / 2, BEAM_Y, BEAM_Z) * Rot(0, 90, 0) * Cylinder(MIRROR_D / 2, MIRROR_T)
    m += Pos(BEAM_X, y0 - MIRROR_T / 2, BEAM_Z) * Rot(90, 0, 0) * Cylinder(MIRROR_D / 2, MIRROR_T)
    return m


def nipples() -> Part:
    n = None
    for x, y in WATER_POS:
        c = Pos(x, y, H + NIPPLE_H / 2) * Cylinder(NIPPLE_D / 2, NIPPLE_H)
        n = c if n is None else n + c
    return n


def build() -> dict[str, Part]:
    return {
        "factory_metal": metal_body(),
        "factory_delrin_base": delrin_base(),
        "factory_pressure_bar": pressure_bar(),
        "factory_mirrors": mirrors(),
        "factory_nipples": nipples(),
    }
