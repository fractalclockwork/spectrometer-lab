"""Corner keeper (DRAFT): drop-in parts for the CURRENT well block that hold the cuvette in the Al corner.

Why: the beam datum is the crossing of the two fibre-port axes, 16.24 / 16.43 from the Al outer
faces. A 12.32 cuvette pressed into the Al corner is centred at 16.21 / 16.21, i.e. on the beam
(0.22 off). The white cup centred the cuvette in the ~17 mm well instead (~2.6 mm off per axis),
so measurements taken with the cup were off-axis. The cup and the fabric pad come out.

Two pieces, both in the well's rear gap (between the cuvette and the black bracket), both kept
out of the bracket windows' height band (15.03-39.91 above the bottom), so no light path is touched:
- BASE: plate on the Al floor (sets the cuvette height) + a low L-collar along the two bracket
  sides with one flexure finger per side pressing the cuvette's foot into the corner.
- TOP:  L-collar in the band above the windows, with a lip resting on the block's top edge,
  and one flexure finger per side pressing the cuvette's upper end into the corner.
Each finger has a 0.6 bump near its free end; its tip sits 12.2 from the Al wall, so cuvettes
12.3-12.6 wide get 0.1-0.4 preload.

Make: 3D print (black PETG / ASA) first; Delrin or PEEK later (1 mm slot cutter for the fingers).
Frame: the well block's (origin at the Al outer corner, +X / +Y along the port faces, Z up).
"""
from __future__ import annotations

from build123d import Box, Part, Polygon, Pos, extrude

from parts import cuvette as cv
from parts import well_block as wb

Z_HEIGHT = 15.0                         # beam above the cuvette's outside bottom (common standard)
BASE_T = wb.BEAM_Z - Z_HEIGHT - wb.FLOOR   # 4.92 on the Al floor
SEAT_Z = wb.FLOOR + BASE_T              # cuvette bottom, 12.47 above the block bottom

CLR = 0.15                              # to the Al walls and the bracket
FACE = 12.8                             # collar inner face, from each Al wall (cuvette 12.3-12.6 + room)
BUMP_TIP = 12.2                         # finger bump tip, from each Al wall
FT, SW = 1.2, 1.0                       # finger thickness, slot behind it
BUMP_W = 2.0
ROOT = 2.5                              # finger root length at the front end
BUMP_FROM_END = 1.5                     # bump centre from the finger's free end

WIN_BOT = wb.BEAM_Z - wb.WIN_H / 2      # 15.03
WIN_TOP = wb.BEAM_Z + wb.WIN_H / 2      # 39.91
BAND_GAP = 0.5                          # keep this far from the window band
LIP_T = 1.2

X0, Y0 = wb.WALL + CLR, wb.WALL + CLR             # front of the gap (Al walls)
X1, Y1 = wb.AL_X - CLR, wb.AL_Y - CLR             # back of the gap (bracket)
XI, YI = wb.WALL + FACE, wb.WALL + FACE           # collar inner faces
CHAMFER_SUM = wb.AL_X + wb.AL_Y - wb.CHAMFER - CLR * 1.5   # rear-corner chamfer line x + y


def _clip_chamfer(p: Part, z0: float, z1: float, grow: float = 0.0) -> Part:
    big = 60.0
    s = CHAMFER_SUM + grow
    tri = Polygon((s - big, big), (big, s - big), (big, big), align=None)
    return p - Pos(0, 0, z0 - 1) * extrude(tri, amount=z1 - z0 + 2)


def _collar(z0: float, z1: float, end_y: float | None = None, end_x: float | None = None,
            ft: float = FT, open_back: bool = False, finger: bool = True) -> Part:
    """Two separate legs along the bracket sides (the rear corner is left open: the 8 mm chamfer
    leaves no room there). Each leg carries one flexure finger, rooted at the front (Al-wall) end,
    free toward the rear corner, with the bump near the free end."""
    h, zc = z1 - z0, z0 + (z1 - z0) / 2
    end = YI - 0.5 if end_y is None else end_y       # leg ends, short of the other leg
    leg_x = Pos((XI + X1) / 2, (Y0 + end) / 2, zc) * Box(X1 - XI, end - Y0, h)
    sw = (X1 + 1 - (XI + ft)) if open_back else SW
    if finger:
        leg_x -= Pos(XI + ft + sw / 2, (Y0 + ROOT + end + 1) / 2, zc) * Box(sw, end + 1 - (Y0 + ROOT), h + 1)
        leg_x += Pos(wb.WALL + BUMP_TIP + (FACE - BUMP_TIP) / 2, end - BUMP_FROM_END, zc) \
            * Box(FACE - BUMP_TIP, BUMP_W, h)
    end = XI - 0.5 if end_x is None else end_x
    leg_y = Pos((X0 + end) / 2, (YI + Y1) / 2, zc) * Box(end - X0, Y1 - YI, h)
    sw = (Y1 + 1 - (YI + ft)) if open_back else SW
    if finger:
        leg_y -= Pos((X0 + ROOT + end + 1) / 2, YI + ft + sw / 2, zc) * Box(end + 1 - (X0 + ROOT), sw, h + 1)
        leg_y += Pos(end - BUMP_FROM_END, wb.WALL + BUMP_TIP + (FACE - BUMP_TIP) / 2, zc) \
            * Box(BUMP_W, FACE - BUMP_TIP, h)
    return _clip_chamfer(leg_x + leg_y, z0, z1)


def base() -> Part:
    plate = Pos((X0 + X1) / 2, (Y0 + Y1) / 2, wb.FLOOR + BASE_T / 2) * Box(X1 - X0, Y1 - Y0, BASE_T)
    plate = _clip_chamfer(plate, wb.FLOOR, SEAT_Z)
    return plate + _collar(SEAT_Z, WIN_BOT - BAND_GAP)


def top() -> Part:
    z0 = WIN_TOP + BAND_GAP
    c = _collar(z0, wb.H)
    # lip over the block's top edge (bracket + rear rim), rear L only
    xo, yo = wb.AL_X + wb.BRK_T, wb.AL_Y + wb.BRK_T
    lip = Pos((XI + xo) / 2, (Y0 + yo) / 2, wb.H + LIP_T / 2) * Box(xo - XI, yo - Y0, LIP_T)
    lip += Pos((X0 + xo) / 2, (YI + yo) / 2, wb.H + LIP_T / 2) * Box(xo - X0, yo - YI, LIP_T)
    lip = _clip_chamfer(lip, wb.H, wb.H + LIP_T, grow=1.5 * CLR + wb.BRK_T)
    return c + lip


# --- one-piece carrier ------------------------------------------------------------------
# Base + top joined by a column in the rear corner. Through the window band the column must stay
# out of both window light paths (window width + 0.5 each side), so it lives in the small region
# behind the cuvette's rear corner edge, bounded by the 8 mm chamfer (P).
WIN_MARGIN = 0.5
COL_Y0 = wb.BEAM_Y + wb.WIN_W / 2 + WIN_MARGIN    # 21.87: +X side, past the window
COL_X0 = wb.BEAM_X + wb.WIN_W / 2 + WIN_MARGIN    # 21.68: +Y side
LEG_GAP = 0.6                                     # finger tips stop this short of the column
HANDLE_W, HANDLE_T, HANDLE_H, HANDLE_HOLE = 12.0, 1.6, 12.0, 5.0

# machined in ONE piece of black PEEK; springs are integral flexure fingers ("spring bars").
# Everything behind a finger is cut away from the bracket side with the 1/8" end mill (tool
# axis horizontal), so: no back wall, and the finger tip / column gap is at least the cutter.
TOOL_D = 3.175
M_FT = 0.7                                        # finger thickness (PEEK)
M_LEG_GAP = TOOL_D + 0.1                          # finger tip to column
E_PEEK = 3600.0                                   # MPa
M_TOP_FINGER_H = 3.0                              # top fingers: lowest 3 mm of the top band;
                                                  # a cutter-wide gap above, then a rigid guide
HANDLE_SUM = 46.9                                 # handle mid-plane x + y (behind a 12.6 cuvette's corner)


def column() -> Part:
    z0, z1 = SEAT_Z, wb.H
    h = z1 - z0
    a = Pos((XI + X1) / 2, (COL_Y0 + Y1) / 2, z0 + h / 2) * Box(X1 - XI, Y1 - COL_Y0, h)
    b = Pos((COL_X0 + X1) / 2, (YI + Y1) / 2, z0 + h / 2) * Box(X1 - COL_X0, Y1 - YI, h)
    return _clip_chamfer(a + b, z0, z1)


def handle() -> Part:
    """Vertical tab on the rear-corner diagonal, above the lip, with a finger hole."""
    from build123d import Cylinder, Rot
    c = HANDLE_SUM / 2
    z0 = wb.H + LIP_T
    tab = Pos(c, c, z0 + HANDLE_H / 2) * Rot(0, 0, -45) * Box(HANDLE_W, HANDLE_T, HANDLE_H)
    hole = Pos(c, c, z0 + HANDLE_H - HANDLE_HOLE / 2 - 2.0) * Rot(0, 0, -45) * Rot(90, 0, 0) \
        * Cylinder(HANDLE_HOLE / 2, HANDLE_T + 2)
    return tab - hole


def carrier() -> Part:
    """One-piece lift-out carrier, machined from black PEEK: base plate + low collar + corner column
    + top collar + lip + handle, with four integral flexure fingers pressing the cuvette into the
    Al corner. Window-band voids and the finger backs are milled from the two bracket sides."""
    end_y, end_x = COL_Y0 - M_LEG_GAP, COL_X0 - M_LEG_GAP
    plate = Pos((X0 + X1) / 2, (Y0 + Y1) / 2, wb.FLOOR + BASE_T / 2) * Box(X1 - X0, Y1 - Y0, BASE_T)
    plate = _clip_chamfer(plate, wb.FLOOR, SEAT_Z)
    lower = _collar(SEAT_Z, WIN_BOT - BAND_GAP, end_y, end_x, ft=M_FT, open_back=True)
    zt = WIN_TOP + BAND_GAP
    upper = _collar(zt, zt + M_TOP_FINGER_H, end_y, end_x, ft=M_FT, open_back=True)
    zg0, zg1 = zt + M_TOP_FINGER_H, zt + M_TOP_FINGER_H + TOOL_D + 0.1
    upper += _collar(zg1, wb.H, end_y, end_x, finger=False)
    # finger roots carry on through the gap (front ends of both legs)
    upper += _clip_chamfer(Pos((XI + X1) / 2, Y0 + ROOT / 2, (zg0 + zg1) / 2) * Box(X1 - XI, ROOT, zg1 - zg0)
                           + Pos(X0 + ROOT / 2, (YI + Y1) / 2, (zg0 + zg1) / 2) * Box(ROOT, Y1 - YI, zg1 - zg0),
                           zg0, zg1)
    xo, yo = wb.AL_X + wb.BRK_T, wb.AL_Y + wb.BRK_T
    lip = Pos((XI + xo) / 2, (Y0 + yo) / 2, wb.H + LIP_T / 2) * Box(xo - XI, yo - Y0, LIP_T)
    lip += Pos((X0 + xo) / 2, (YI + yo) / 2, wb.H + LIP_T / 2) * Box(xo - X0, yo - YI, LIP_T)
    lip = _clip_chamfer(lip, wb.H, wb.H + LIP_T, grow=1.5 * CLR + wb.BRK_T)
    return plate + lower + column() + upper + lip + handle()


def finger_force(height: float, deflection: float) -> float:
    """Cantilever tip force (N) for one finger: F = 3 E I d / L^3, load at the bump."""
    length = (COL_Y0 - M_LEG_GAP - BUMP_FROM_END) - (Y0 + ROOT)
    inertia = height * M_FT ** 3 / 12
    return 3 * E_PEEK * inertia * deflection / length ** 3


def carrier_report() -> dict[str, float]:
    col = column()
    top_h, low_h = M_TOP_FINGER_H, WIN_BOT - BAND_GAP - SEAT_Z
    return {
        "top_finger_N_at_0.12": finger_force(top_h, 0.12),
        "top_finger_N_at_0.40": finger_force(top_h, 0.40),
        "low_finger_N_at_0.12": finger_force(low_h, 0.12),
        "low_finger_N_at_0.40": finger_force(low_h, 0.40),
        "column_section_mm2": col.volume / (wb.H - SEAT_Z),
        "column_to_x_window_edge": COL_Y0 - (wb.BEAM_Y + wb.WIN_W / 2),
        "finger_free_length": (COL_Y0 - M_LEG_GAP) - (Y0 + ROOT),
        "handle_top_above_block": LIP_T + HANDLE_H,
        "cuvette_top_above_block": SEAT_Z + cv.LENGTH - wb.H,
    }


def cuvette_seat() -> tuple[float, float, float]:
    """Cuvette centre (block frame) pressed into the Al corner, outside bottom Z."""
    return wb.WALL + cv.OUT_W / 2, wb.WALL + cv.OUT_W / 2, SEAT_Z


def build() -> dict[str, Part]:
    return {"keeper_base": base(), "keeper_top": top()}


def report() -> dict[str, float]:
    return {
        "base_thickness": BASE_T,
        "seat_z": SEAT_Z,
        "lower_band_height": WIN_BOT - BAND_GAP - SEAT_Z,
        "upper_band_height": wb.H - (WIN_TOP + BAND_GAP),
        "collar_wall": X1 - XI,
        "finger_free_length": (YI - 0.5) - (Y0 + ROOT),
        "back_wall_behind_slot": X1 - (XI + FT + SW),
        "preload_on_12.32": cv.OUT_W - BUMP_TIP,
        "cuvette_off_beam": ((wb.WALL + cv.OUT_W / 2 - wb.BEAM_X) ** 2
                             + (wb.WALL + cv.OUT_W / 2 - wb.BEAM_Y) ** 2) ** 0.5,
    }
