"""LS 55 sample-compartment holder tray (purple formed sheet), installed orientation.

Frame (also the assembly frame)
- X along the 150 mm length, centred: X=0 at mid-length; +X to the right seen from the door.
- Y from the front: Y=0 at the flange outer face (door side), +Y toward the instrument (rear).
- Z up; main-leg top face on Z=0; flange hangs down at the front.

Positions marked P are photo estimates (±1–2 mm). See reference/tray/dims.md.
"""
from __future__ import annotations

from build123d import Box, Cylinder, Part, Pos, Rot, SlotCenterToCenter, extrude

L = 150.0           # M
W = 76.78           # M main leg, flange outer face -> free edge
T = 2.00            # M
FLANGE_H = 33.0     # P 32–35

# A: 2 round holes
A_D, A_CC, A_FROM_FREE = 5.7, 93.8, 21.5            # D/P
# B: captive spring studs (tray -> instrument)
B_X, B_FROM_FREE, B_HEAD_D, B_HEAD_H = 129.95 / 2, 42.0, 8.0, 8.0   # D: C-C 129.95 (instrument index studs = quick-release socket centres, tmp/supplement_4); rest P
# C: angled slot pair that takes the well block's 2 x M4 (20 C-C)
C_W, C_LEN, C_FROM_FREE, C_X, C_ANGLE = 5.8, 12.86, 30.0, 10.0, 45.0   # M width/len; P rest
# D: rect slot (left), E: round hole (right)
D_SIZE, E_D, DE_X, DE_FROM_FREE = (5.9, 10.0), 6.0, 65.0, 62.0       # P
# F: flange window
F_W, F_H = 20.98, 20.91  # M; centred in the flange (P)

SLOT_C_Y = W - C_FROM_FREE  # mid-point of the block's two mount screws


def build(with_studs: bool = True) -> Part:
    tray = Pos(0, W / 2, -T / 2) * Box(L, W, T)
    tray += Pos(0, T / 2, -FLANGE_H / 2) * Box(L, T, FLANGE_H)

    for sx in (-1, 1):
        tray -= Pos(sx * A_CC / 2, W - A_FROM_FREE, -T / 2) * Cylinder(A_D / 2, T + 2)
        tray -= Pos(sx * B_X, W - B_FROM_FREE, -T / 2) * Cylinder(3.0, T + 2)
        slot = SlotCenterToCenter(C_LEN - C_W, C_W, rotation=sx * C_ANGLE)
        tray -= Pos(sx * C_X, SLOT_C_Y, -T - 1) * extrude(slot, amount=T + 2)

    tray -= Pos(-DE_X, W - DE_FROM_FREE, -T / 2) * Box(*D_SIZE, T + 2)
    tray -= Pos(DE_X, W - DE_FROM_FREE, -T / 2) * Cylinder(E_D / 2, T + 2)
    tray -= Pos(0, T / 2, -FLANGE_H / 2) * Box(F_W, T + 2, F_H)

    if with_studs:  # knurled stud heads above the leg — clearance envelope only
        for sx in (-1, 1):
            tray += Pos(sx * B_X, W - B_FROM_FREE, B_HEAD_H / 2) * Cylinder(B_HEAD_D / 2, B_HEAD_H)
    return tray
