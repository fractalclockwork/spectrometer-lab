"""Cuvette socket (DRAFT) — one-piece replacement for the Al well block + bracket + fabric + cup.

Machined from black PEEK or Al. Uses the well block's frame and datums, so it drops onto the tray
in the same place:
- origin at the front (door-side) outer corner, +X / +Y along the two front faces, Z up from the bottom
- same 2 x M4 bottom pattern (20 C-C) -> same slot pair C on the tray
- pocket centred on the beam datum (fibre-port axis crossing), not pressed into a corner
- floor set so the beam is 13.5 above the cuvette's inside base (factory holder L2250140)

Optics: two rear faces get the bracket's 9.87 x 24.88 windows (excitation in / emission out);
two front faces get the Ø7.91 fibre ports (transmission), all on the beam datum.
"""
from __future__ import annotations

import math

from build123d import Box, Cylinder, Part, Pos, Rot

from parts import cuvette as cv
from parts import well_block as wb

# --- envelope (keep the current block + bracket envelope so nothing around it changes) ------
SIZE_X = 29.3          # current 29.25 / 29.39 incl. bracket
SIZE_Y = 29.3
H = wb.H               # 49.55; cuvette top (frosted band) stands ~8 above, as now

# --- pocket -----------------------------------------------------------------------------
POCKET = 12.50         # cuvette measured 12.32 -> 0.09 clearance per side (check your cuvettes)
INSIDE_BASE_TO_BEAM = 13.5   # factory spec
FLOOR_Z = wb.BEAM_Z - INSIDE_BASE_TO_BEAM - cv.BOTTOM   # 27.47 - 13.5 - 1.25 = 12.72
# pocket mouth: break edges 0.5 x 45° (drawing note, not modelled)

# --- corner relief for the cutter --------------------------------------------------------
TOOL_D = 3.175         # 1/8" end mill (to confirm)
RELIEF_D = 3.30        # relief bore centred on each pocket corner (drill or plunge)
# centred on the corner -> clears the fillet the end mill leaves; overcuts r into each wall

# --- optics -------------------------------------------------------------------------------
WIN_W, WIN_H = wb.WIN_W, wb.WIN_H      # 9.87 x 24.88 rear windows
PORT_D = wb.PORT_D                     # 7.91 front fibre ports

# --- mount --------------------------------------------------------------------------------
MOUNT_HOLES = wb.MOUNT_HOLES           # same pattern as the current block
M4_TAP_D = 3.3
M4_DEPTH = 8.0                         # < FLOOR_Z, so blind


def corners() -> list[tuple[float, float]]:
    h = POCKET / 2
    return [(wb.BEAM_X + sx * h, wb.BEAM_Y + sy * h) for sx in (-1, 1) for sy in (-1, 1)]


def build() -> Part:
    body = Pos(SIZE_X / 2, SIZE_Y / 2, H / 2) * Box(SIZE_X, SIZE_Y, H)

    depth = H - FLOOR_Z
    body -= Pos(wb.BEAM_X, wb.BEAM_Y, FLOOR_Z + depth / 2 + 0.5) * Box(POCKET, POCKET, depth + 1)
    for x, y in corners():
        body -= Pos(x, y, FLOOR_Z + depth / 2 + 0.5) * Cylinder(RELIEF_D / 2, depth + 1)

    # rear windows (old bracket faces, +X and +Y), through to the pocket
    rear_x = SIZE_X - (wb.BEAM_X + POCKET / 2) + 1
    body -= Pos(wb.BEAM_X + POCKET / 2 + rear_x / 2, wb.BEAM_Y, wb.BEAM_Z) * Box(rear_x, WIN_W, WIN_H)
    rear_y = SIZE_Y - (wb.BEAM_Y + POCKET / 2) + 1
    body -= Pos(wb.BEAM_X, wb.BEAM_Y + POCKET / 2 + rear_y / 2, wb.BEAM_Z) * Box(WIN_W, rear_y, WIN_H)

    # front fibre ports (old Al faces, X=0 and Y=0)
    wall = wb.BEAM_X - POCKET / 2 + 1
    body -= Pos(wall / 2 - 0.5, wb.BEAM_Y, wb.BEAM_Z) * Rot(0, 90, 0) * Cylinder(PORT_D / 2, wall + 1)
    wall = wb.BEAM_Y - POCKET / 2 + 1
    body -= Pos(wb.BEAM_X, wall / 2 - 0.5, wb.BEAM_Z) * Rot(90, 0, 0) * Cylinder(PORT_D / 2, wall + 1)

    for x, y in MOUNT_HOLES:
        body -= Pos(x, y, M4_DEPTH / 2) * Cylinder(M4_TAP_D / 2, M4_DEPTH)
    return body


def report() -> dict[str, float]:
    return {
        "floor_z": FLOOR_Z,
        "pocket_depth": H - FLOOR_Z,
        "front_wall": min(wb.BEAM_X, wb.BEAM_Y) - POCKET / 2,
        "rear_wall": min(SIZE_X - wb.BEAM_X, SIZE_Y - wb.BEAM_Y) - POCKET / 2,
        "relief_wall_min": min(wb.BEAM_X, wb.BEAM_Y, SIZE_X - wb.BEAM_X, SIZE_Y - wb.BEAM_Y)
        - POCKET / 2 - RELIEF_D / 2,
        "hole_to_relief_min": min(math.hypot(hx - x, hy - y) for hx, hy in MOUNT_HOLES for x, y in corners()),
    }
