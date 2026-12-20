"""Reference assembly: tray + current well block + cuvette + beam axes (tray frame).

Mates
- Block bottom on the tray top (Z=0), rotated 45° so the Al corner faces the door and the
  bracket windows face the two rear instrument windows (photos 8418–8420).
- Midpoint of the block's two M4 holes over slot pair C (X=0, Y=SLOT_C_Y, P).
- Cuvette stands on the Al floor (white cup removed — it will be replaced), pressed into the Al corner.
Beam axes (user: excitation enters on the left): excitation rear-left -> front-right through the
beam datum (port-axis crossing; continues out the front-right Al port); emission at 90° toward the rear-right window.
"""
from __future__ import annotations

import math

from build123d import Compound, Cylinder, Location, Part, Pos, Rot, Vector

from parts import compact_holder as ch, corner_insert as ci, corner_keeper as ck, lasercut_keeper as lk, cuvette, cuvette_socket as sock, factory_block as fb, four_window_holder as fw, tray, well_block as wb

BEAM_LEN = 70.0
BEAM_D = 0.6


def block_location() -> Location:
    hx, hy = wb.HOLE_MID
    return Pos(0, tray.SLOT_C_Y, 0) * Rot(0, 0, 45) * Pos(-hx, -hy, 0)


def beam_centre() -> Vector:
    """Crossing point of the two port axes (beam datum) in the tray frame."""
    return (block_location() * Pos(wb.BEAM_X, wb.BEAM_Y, wb.BEAM_Z)).position


def cuvette_centre() -> Vector:
    """Cuvette axis where the current block holds it (pressed into the Al corner)."""
    return (block_location() * Pos(wb.CUV_CX, wb.CUV_CY, wb.BEAM_Z)).position


def _beam(direction_deg: float, length: float, start: Vector) -> Part:
    # thin rod from `start` along the XY direction `direction_deg` (0° = +X)
    rod = Pos(0, 0, length / 2) * Cylinder(BEAM_D / 2, length)
    return Pos(start.X, start.Y, start.Z) * Rot(0, 0, direction_deg) * Rot(0, 90, 0) * rod


def build(variant: str = "block") -> dict[str, Part]:
    """'block' = current well block (as found); 'socket' = new cuvette socket;
    'factory' = L2250140 draft from the User's Guide; '4window' = standard four-window holder draft;
    'compact' = QA36-style holder draft;
    'keeper' = current block + corner keeper (cuvette held in the Al corner);
    'carrier' = current block + one-piece lift-out carrier with handle;
    'lasercut' = current block + laser-cut acrylic keeper (glued stack);
    'insert' = current block + 3D-printed corner insert only (cuvette on the Al floor)."""
    loc = block_location()
    c = beam_centre()
    parts: dict[str, Part] = {"tray": tray.build()}
    if variant == "block":
        cc = cuvette_centre()
        for name, p in wb.build().items():
            parts[name] = loc * p
        parts["cuvette"] = Pos(cc.X, cc.Y, wb.FLOOR) * Rot(0, 0, 45) * cuvette.build()
    elif variant == "socket":
        parts["cuvette_socket"] = loc * sock.build()
        parts["cuvette"] = Pos(c.X, c.Y, sock.FLOOR_Z) * Rot(0, 0, 45) * cuvette.build()
    elif variant == "factory":
        for name, p in fb.build().items():
            parts[name] = loc * p
        parts["cuvette"] = Pos(c.X, c.Y, fb.SEAT_Z) * Rot(0, 0, 45) * cuvette.build()
    elif variant == "4window":
        parts["four_window_holder"] = loc * fw.build()
        sx, sy, sz = fw.cuvette_seat()
        sc = (loc * Pos(sx, sy, sz)).position
        parts["cuvette"] = Pos(sc.X, sc.Y, sc.Z) * Rot(0, 0, 45) * cuvette.build()
    elif variant == "keeper":
        for name, p in wb.build().items():
            parts[name] = loc * p
        for name, p in ck.build().items():
            parts[name] = loc * p
        sc = (loc * Pos(*ck.cuvette_seat())).position
        parts["cuvette"] = Pos(sc.X, sc.Y, sc.Z) * Rot(0, 0, 45) * cuvette.build()
    elif variant == "carrier":
        for name, p in wb.build().items():
            parts[name] = loc * p
        parts["carrier"] = loc * ck.carrier()
        sc = (loc * Pos(*ck.cuvette_seat())).position
        parts["cuvette"] = Pos(sc.X, sc.Y, sc.Z) * Rot(0, 0, 45) * cuvette.build()
    elif variant == "insert":
        for name, p in wb.build().items():
            parts[name] = loc * p
        for name, p in ci.build().items():
            parts[name] = loc * p
        sc = (loc * Pos(*ci.cuvette_seat())).position
        parts["cuvette"] = Pos(sc.X, sc.Y, sc.Z) * Rot(0, 0, 45) * cuvette.build()
    elif variant == "lasercut":
        for name, p in wb.build().items():
            parts[name] = loc * p
        for name, p in lk.build().items():
            parts[name] = loc * p
        sc = (loc * Pos(*lk.cuvette_seat())).position
        parts["cuvette"] = Pos(sc.X, sc.Y, sc.Z) * Rot(0, 0, 45) * cuvette.build()
    elif variant == "compact":
        parts["compact_holder"] = loc * ch.build()
        parts["compact_spring"] = loc * ch.spring()
        sc = (loc * Pos(*ch.cuvette_seat())).position
        parts["cuvette"] = Pos(sc.X, sc.Y, sc.Z) * Rot(0, 0, 45) * cuvette.build()
    else:
        raise ValueError(variant)
    # excitation: enters from rear-left (direction -45°, toward front-right), through the centre
    half = BEAM_LEN / 2
    exc_start = c + Vector(-math.cos(math.radians(45)), math.sin(math.radians(45)), 0) * half
    parts["beam_excitation"] = _beam(-45, BEAM_LEN, exc_start)
    parts["beam_emission"] = _beam(45, half, c)
    return parts


def as_compound(parts: dict[str, Part], label: str = "ls55_reference_assembly") -> Compound:
    out = []
    for name, p in parts.items():
        p.label = name
        out.append(p)
    return Compound(children=out, label=label)
