"""Current LS 55 well insert: Al L-body + black formed bracket (reference only).

Local frame
- Origin at the outer corner of the Al "L" (the corner that faces the door when installed).
- +X / +Y run along the two Al outer faces ("port faces"); Z up, bottom (mount) face on Z=0.
- The black bracket closes the +X and +Y sides; its windows face the instrument's rear windows.

Status per value: M measured, D derived, P photo estimate, ? assumed. See reference/well_block/dims.md.
"""
from __future__ import annotations

import math

from build123d import Box, Cylinder, Part, Polygon, Pos, Rot, extrude

# --- Al body -----------------------------------------------------------------
AL_X = 27.74          # M 8404
AL_Y = 27.42          # M 8405
H = 49.55             # M 8361; D 18.13+7.91+23.51
WALL = 10.05          # M 8357 — both port walls (cuvette centre 16.2–16.4 from each face)
FLOOR = 49.55 - 42.0  # D: bore depth 42 to the Al floor (user) -> 7.55
CHAMFER = 8.0         # P 8417 — vertical chamfer at the bracket corner

# --- beam / ports: THE beam datum --------------------------------------------
# The fibre-port holes are the best-measured features; the beam is defined by their centres.
# Convention (user): the shorter reading is toward the top / the instrument, the longer toward
# the bottom / the door (= the Al outside corner).
PORT_D = 7.91         # M 8382 (both faces)
# 18.13 (shorter) is to the TOP, 23.51 (longer) to the bottom (user, 2026-12-19)
BEAM_Z = 23.51 + PORT_D / 2       # = 27.47 above the bottom; check: 49.55 - 18.13 - 3.955 = 27.47
# face X=0 ("face A", 8378/8379): 12.47 to the corner edge, 9.01 to the bracket edge
PORT_A_FROM_CORNER = 12.47 + PORT_D / 2   # 16.43 -> beam Y in the local frame
# face Y=0 ("face B", 8384/8385): 12.28 to the corner edge, 9.22 to the bracket edge
PORT_B_FROM_CORNER = 12.28 + PORT_D / 2   # 16.24 -> beam X in the local frame
# Which physical face is A vs B (and which carries the 27.74 vs 27.42 side) is not recorded;
# the two values differ by 0.19, inside the reading spread.
BEAM_X = PORT_B_FROM_CORNER       # the two port axes cross here: the beam / sample centre
BEAM_Y = PORT_A_FROM_CORNER

# --- mount holes (bottom face) ----------------------------------------------
M4_TAP_D = 3.3        # M4 tap drill; M: minor ~3.16, shank 4.00
M4_DEPTH = 8.0        # ?
HOLE_EDGE = 5.3       # D: 3.70 edge + 1.6 radius, from the near port face
HOLE_PITCH = 20.00    # D: (23.15 + 16.84) / 2
# holes on a line parallel to the chamfer, symmetric about the corner diagonal (P 8416/8417)
_far = HOLE_EDGE + HOLE_PITCH / math.sqrt(2)
MOUNT_HOLES = ((HOLE_EDGE, _far), (_far, HOLE_EDGE))

# --- black bracket ------------------------------------------------------------
BRK_T = 1.6           # D: envelope 29.25 / 29.39 minus Al 27.74 / 27.42 (1.5–2.0)
WIN_W = 9.87          # M 8397 (horizontal)
WIN_H = 24.88         # M 8396 (vertical); 9.59 to top, 15.01 to bottom -> centre 27.45 above bottom

# --- cuvette as the current block holds it -------------------------------------
CUV_W = 12.32         # M 8362/8363
# fabric pad presses the cuvette into the Al corner -> centre 16.21 from each face,
# i.e. 0.03 / 0.22 off the beam datum. The new socket centres the cuvette on the beam instead.
CUV_CX = WALL + CUV_W / 2
CUV_CY = WALL + CUV_W / 2
HOLE_MID = ((MOUNT_HOLES[0][0] + MOUNT_HOLES[1][0]) / 2,
            (MOUNT_HOLES[0][1] + MOUNT_HOLES[1][1]) / 2)


def al_body() -> Part:
    body = Pos(AL_X / 2, AL_Y / 2, H / 2) * Box(AL_X, AL_Y, H)
    # well: open toward the bracket sides (+X, +Y) above the floor
    wx, wy = AL_X - WALL + 1, AL_Y - WALL + 1
    body -= Pos(WALL + wx / 2, WALL + wy / 2, FLOOR + (H - FLOOR + 1) / 2) * Box(wx, wy, H - FLOOR + 1)
    # chamfer on the bracket corner (affects the floor only above it is already open)
    tri = Polygon((AL_X - CHAMFER - 1, AL_Y + 1), (AL_X + 1, AL_Y - CHAMFER - 1), (AL_X + 1, AL_Y + 1), align=None)  # legs = CHAMFER on the body edges
    body -= extrude(tri, amount=H)
    # side ports through both Al walls (axis through the cuvette centre)
    body -= Pos(WALL / 2, BEAM_Y, BEAM_Z) * Rot(0, 90, 0) * Cylinder(PORT_D / 2, WALL + 2)
    body -= Pos(BEAM_X, WALL / 2, BEAM_Z) * Rot(90, 0, 0) * Cylinder(PORT_D / 2, WALL + 2)
    # M4 mount holes in the bottom face
    for x, y in MOUNT_HOLES:
        body -= Pos(x, y, M4_DEPTH / 2) * Cylinder(M4_TAP_D / 2, M4_DEPTH)
    return body


def bracket() -> Part:
    leg_x = Pos(AL_X + BRK_T / 2, (AL_Y + BRK_T) / 2, H / 2) * Box(BRK_T, AL_Y + BRK_T, H)
    leg_y = Pos(AL_X / 2, AL_Y + BRK_T / 2, H / 2) * Box(AL_X, BRK_T, H)
    brk = leg_x + leg_y
    brk -= Pos(AL_X + BRK_T / 2, BEAM_Y, BEAM_Z) * Box(BRK_T + 1, WIN_W, WIN_H)
    brk -= Pos(BEAM_X, AL_Y + BRK_T / 2, BEAM_Z) * Box(WIN_W, BRK_T + 1, WIN_H)
    return brk


def build() -> dict[str, Part]:
    return {"well_block_al": al_body(), "well_block_bracket": bracket()}
