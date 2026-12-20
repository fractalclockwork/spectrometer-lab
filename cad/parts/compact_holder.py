"""Compact four-slot cuvette holder (DRAFT), after the eCuvettes QA36, fitted to the LS 55 tray.

QA36 (bought-in reference, $40): 24 x 24 x 40 black block, 14.5 square pocket, a leaf spring
screwed to the top that pushes the cuvette against the opposite wall, four tall round-ended slots,
two threaded inserts in the bottom.

What changes for the LS 55 (same frame as the well block: origin at the front/door corner,
+X / +Y along the two front faces, Z up from the bottom):
- bottom: the current block's 2 x M4 (20 C-C, diagonal) -> same tray slot pair C, same 45° position
- rear (instrument) corner keeps the current block's 8 mm chamfer, so nothing new sits closer to
  the instrument than today; envelope 29.3 square like the current block + bracket
- the two REAR walls are the datum: a nominal 12.5 cuvette pressed against them is centred on the
  beam datum (fibre-port axis crossing)
- one leaf spring in the FRONT corner, screwed to the top face, presses the cuvette's front edge
  along the diagonal, i.e. into the rear corner: located in both X and Y (the QA36 locates one axis)
- pocket 14.5 like the QA36: 12.5 cuvette + 2.0 spring gap on the front side
- four identical 8 wide x 18 tall round-ended slots centred on the beam (r = 4, millable with 1/8")
- Z-height 15 (beam above the cuvette's outside bottom)

Spring: 0.25 stainless strip, 4 wide, bowed; drawn flat at its contact position. Material: Al
(black anodise) or black PEEK; in PEEK use M4 brass threaded inserts in the bottom, as the QA36 does.
"""
from __future__ import annotations

import math

from build123d import Box, Cylinder, Part, Polygon, Pos, Rot, SlotOverall, extrude

from parts import cuvette as cv
from parts import well_block as wb

SIZE = 29.3
H = 40.0                # QA36 height; a 45 cuvette stands ~17 proud for grip
CHAMFER = wb.CHAMFER    # 8 at the rear corner, as the current block

CUV_NOM = 12.50
POCKET = 14.50          # QA36 inner size
GAP = POCKET - CUV_NOM  # spring side
Z_HEIGHT = 15.0
FLOOR_Z = wb.BEAM_Z - Z_HEIGHT          # 12.47
TOOL_D = 3.175
RELIEF_D = 3.30

# pocket: rear (datum) walls at beam + 6.25
P_X1, P_Y1 = wb.BEAM_X + CUV_NOM / 2, wb.BEAM_Y + CUV_NOM / 2
P_X0, P_Y0 = P_X1 - POCKET, P_Y1 - POCKET

SLOT_W, SLOT_L = 8.0, 18.0              # round ends r = 4

# leaf spring in the front corner
SPRING_W, SPRING_T = 4.0, 0.25
SPRING_BOTTOM = FLOOR_Z + 4.0
SCREW_TAP_D = 1.6                       # M2
SCREW_DEPTH = 5.0
SCREW_XY = (4.6, 4.8)                   # on the front-corner diagonal, outside the pocket

MOUNT_HOLES = wb.MOUNT_HOLES
M4_TAP_D = 3.3
M4_DEPTH = 8.0

U = (-1 / math.sqrt(2), -1 / math.sqrt(2))   # from the beam toward the front corner


def corners() -> list[tuple[float, float]]:
    return [(x, y) for x in (P_X0, P_X1) for y in (P_Y0, P_Y1)]


def _slot_bar(along: str) -> Part:
    if along == "x":
        bar = Rot(0, 90, 0) * extrude(SlotOverall(SLOT_L, SLOT_W), amount=SIZE, both=True)
    else:
        bar = Rot(-90, 0, 0) * extrude(SlotOverall(SLOT_L, SLOT_W, rotation=90), amount=SIZE, both=True)
    return Pos(wb.BEAM_X, wb.BEAM_Y, wb.BEAM_Z) * bar


def build() -> Part:
    body = Pos(SIZE / 2, SIZE / 2, H / 2) * Box(SIZE, SIZE, H)
    tri = Polygon((SIZE - CHAMFER - 1, SIZE + 1), (SIZE + 1, SIZE - CHAMFER - 1), (SIZE + 1, SIZE + 1), align=None)  # legs = CHAMFER
    body -= extrude(tri, amount=H)

    depth = H - FLOOR_Z
    body -= Pos((P_X0 + P_X1) / 2, (P_Y0 + P_Y1) / 2, FLOOR_Z + depth / 2 + 0.5) * Box(POCKET, POCKET, depth + 1)
    for x, y in corners():
        body -= Pos(x, y, FLOOR_Z + depth / 2 + 0.5) * Cylinder(RELIEF_D / 2, depth + 1)

    body -= _slot_bar("x")
    body -= _slot_bar("y")

    sx, sy = SCREW_XY
    body -= Pos(sx, sy, H - SCREW_DEPTH / 2) * Cylinder(SCREW_TAP_D / 2, SCREW_DEPTH)
    for x, y in MOUNT_HOLES:
        body -= Pos(x, y, M4_DEPTH / 2) * Cylinder(M4_TAP_D / 2, M4_DEPTH)
    return body


def spring_distance() -> float:
    """Distance along the diagonal from the beam to the spring's inner face (touching a nominal cuvette edge)."""
    return CUV_NOM / 2 * math.sqrt(2) + 0.05


def spring() -> Part:
    d = spring_distance() + SPRING_T / 2
    cx, cy = wb.BEAM_X + U[0] * d, wb.BEAM_Y + U[1] * d
    leg_h = H - SPRING_BOTTOM
    leg = Pos(cx, cy, SPRING_BOTTOM + leg_h / 2) * Rot(0, 0, 45) * Box(SPRING_T, SPRING_W, leg_h)
    # tab over the top face out to the screw
    sx, sy = SCREW_XY
    tab_len = math.hypot(cx - sx, cy - sy) + 3.0
    mx, my = (cx + sx) / 2 + U[0] * 1.5, (cy + sy) / 2 + U[1] * 1.5
    tab = Pos(mx, my, H + SPRING_T / 2) * Rot(0, 0, 45) * Box(tab_len, SPRING_W, SPRING_T)
    return leg + tab


def cuvette_seat() -> tuple[float, float, float]:
    """Measured 12.32 cuvette pressed into the rear (datum) corner."""
    return P_X1 - cv.OUT_W / 2, P_Y1 - cv.OUT_W / 2, FLOOR_Z


def report() -> dict[str, float]:
    sx, sy = SCREW_XY
    relief_front = (P_X0, P_Y0)
    chamfer_gap = ((2 * SIZE - CHAMFER) - (P_X1 + P_Y1)) / math.sqrt(2) - RELIEF_D / 2
    return {
        "floor_z": FLOOR_Z,
        "front_wall_min": min(P_X0, P_Y0),
        "rear_wall_min": SIZE - max(P_X1, P_Y1),
        "wall_at_rear_chamfer": chamfer_gap,
        "screw_to_relief": math.hypot(sx - relief_front[0], sy - relief_front[1]) - RELIEF_D / 2 - SCREW_TAP_D / 2,
        "screw_to_face": min(sx, sy) - SCREW_TAP_D / 2,
        "slot_bottom_above_floor": wb.BEAM_Z - SLOT_L / 2 - FLOOR_Z,
        "slot_top_below_top": H - (wb.BEAM_Z + SLOT_L / 2),
        "cuvette_off_beam": math.hypot(cuvette_seat()[0] - wb.BEAM_X, cuvette_seat()[1] - wb.BEAM_Y),
    }
