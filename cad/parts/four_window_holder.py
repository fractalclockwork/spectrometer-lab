"""Four-window cuvette holder (DRAFT): the industry-standard layout, fitted to the LS 55 tray.

A square block with a 12.5 mm square cuvette pocket and four identical windows, two coaxial
pairs at 90°, all on one beam height. Any face can take excitation, emission or transmission, so
the same block serves 90° fluorescence (instrument windows) and straight-through absorbance
(fibre or mirror on the front faces). This is the layout of the common fibre-coupled 4-way holders;
those use SMA905 ports, which are left off here because the LS 55 beam arrives free-space.

Fitted to this instrument (same frame as the well block and the socket draft):
- origin at the front (door-side) outer corner, +X / +Y along the two front faces, Z up from the bottom
- same 2 x M4 bottom pattern (20 C-C) -> same tray slot pair C, same envelope (29.3 square)
- pocket centred on the beam datum (fibre-port axis crossing)
- Z-height 15 mm (beam above the cuvette's OUTSIDE bottom), the common standard; the factory spec
  of 13.5 above the inside base is the same thing for a cuvette with a 1.5 mm bottom
- two ball-plunger holes in the rear faces press the cuvette into the front (datum) corner,
  below the windows, so the cuvette sits in a repeatable place

Machining (1/8" end mill): Ø3.30 relief at each pocket corner; window corners radiused 1.6
(what the cutter leaves when the window is milled from the face); break edges 0.5 x 45°.
"""
from __future__ import annotations

import math

from build123d import Box, Cylinder, Part, Pos, RectangleRounded, Rot, extrude

from parts import cuvette as cv
from parts import well_block as wb

# --- envelope -----------------------------------------------------------------------------
SIZE = 29.3            # same as the current block + bracket and the socket draft
H = wb.H               # 49.55: cuvette stands ~8 proud for grip

# --- pocket ---------------------------------------------------------------------------------
POCKET = 12.50         # cuvette 12.32 -> 0.09 per side
Z_HEIGHT = 15.0        # beam above the cuvette's outside bottom (standard; 8.5 and 20 also exist)
FLOOR_Z = wb.BEAM_Z - Z_HEIGHT          # 12.47
TOOL_D = 3.175         # 1/8" end mill
RELIEF_D = 3.30

# --- windows (all four identical, centred on the beam) -------------------------------------------
WIN_W = 10.0           # horizontal; the instrument's rear windows (bracket) are 9.87
WIN_H = 12.0           # vertical; beam image is 9 high (User's Guide p. 51) + 1.5 each side
WIN_R = 1.6            # corner radius left by the 1/8" cutter

# --- cuvette retention ------------------------------------------------------------------------
PLUNGER_TAP_D = 2.5    # M3 ball plunger, one per rear face (?)
PLUNGER_Z = FLOOR_Z + 5.0

# --- mount ---------------------------------------------------------------------------------
MOUNT_HOLES = wb.MOUNT_HOLES
M4_TAP_D = 3.3
M4_DEPTH = 8.0

CX, CY = wb.BEAM_X, wb.BEAM_Y          # pocket / beam centre in the block frame


def corners() -> list[tuple[float, float]]:
    h = POCKET / 2
    return [(CX + sx * h, CY + sy * h) for sx in (-1, 1) for sy in (-1, 1)]


def _window_bar(along: str) -> Part:
    """Rounded-rectangle prism through the whole block along X or Y, centred on the beam."""
    if along == "x":    # sketch X -> height (global Z), sketch Y -> width (global Y)
        prism = Rot(0, 90, 0) * extrude(RectangleRounded(WIN_H, WIN_W, WIN_R), amount=SIZE, both=True)
    else:               # sketch X -> width (global X), sketch Y -> height (global Z)
        prism = Rot(-90, 0, 0) * extrude(RectangleRounded(WIN_W, WIN_H, WIN_R), amount=SIZE, both=True)
    return Pos(CX, CY, wb.BEAM_Z) * prism


def build() -> Part:
    body = Pos(SIZE / 2, SIZE / 2, H / 2) * Box(SIZE, SIZE, H)

    depth = H - FLOOR_Z
    body -= Pos(CX, CY, FLOOR_Z + depth / 2 + 0.5) * Box(POCKET, POCKET, depth + 1)
    for x, y in corners():
        body -= Pos(x, y, FLOOR_Z + depth / 2 + 0.5) * Cylinder(RELIEF_D / 2, depth + 1)

    body -= _window_bar("x")
    body -= _window_bar("y")

    # ball plungers through the rear faces (+X, +Y), on the cuvette axis lines
    rx = SIZE - (CX + POCKET / 2) + 1
    body -= Pos(CX + POCKET / 2 + rx / 2 - 0.5, CY, PLUNGER_Z) * Rot(0, 90, 0) * Cylinder(PLUNGER_TAP_D / 2, rx)
    ry = SIZE - (CY + POCKET / 2) + 1
    body -= Pos(CX, CY + POCKET / 2 + ry / 2 - 0.5, PLUNGER_Z) * Rot(90, 0, 0) * Cylinder(PLUNGER_TAP_D / 2, ry)

    for x, y in MOUNT_HOLES:
        body -= Pos(x, y, M4_DEPTH / 2) * Cylinder(M4_TAP_D / 2, M4_DEPTH)
    return body


def cuvette_seat() -> tuple[float, float, float]:
    """Cuvette centre (block frame) when the plungers hold it in the front corner, outside bottom Z."""
    clear = (POCKET - cv.OUT_W) / 2
    return CX - clear, CY - clear, FLOOR_Z


def report() -> dict[str, float]:
    return {
        "floor_z": FLOOR_Z,
        "pocket_depth": H - FLOOR_Z,
        "front_wall": min(CX, CY) - POCKET / 2,
        "rear_wall": min(SIZE - CX, SIZE - CY) - POCKET / 2,
        "relief_wall_min": min(CX, CY, SIZE - CX, SIZE - CY) - POCKET / 2 - RELIEF_D / 2,
        "window_bottom_above_floor": wb.BEAM_Z - WIN_H / 2 - FLOOR_Z,
        "plunger_below_window": (wb.BEAM_Z - WIN_H / 2) - (PLUNGER_Z + PLUNGER_TAP_D / 2),
        "hole_to_relief_min": min(math.hypot(hx - x, hy - y) for hx, hy in MOUNT_HOLES for x, y in corners()),
    }
