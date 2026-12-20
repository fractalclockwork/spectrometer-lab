"""Standard 10 mm quartz fluorescence cuvette as measured (reference only).

Local frame: centred in X/Y, outside bottom on Z=0.
"""
from __future__ import annotations

from build123d import Box, Part, Pos

OUT_W = 12.32       # M 8362/8363
LENGTH = 45.01      # M 8364
PATH = 10.0         # ? nominal 10 mm path -> side walls 1.16
BOTTOM = 1.25       # ? typical; not measured
WINDOW_Z0 = 2.0     # M 8408 (≈1.96): polished windows start above the outside bottom
WINDOW_H = 36.05    # M (user): full polished-window height
FROST_TOP = 8.02    # M 8407: frosted band at the top

INNER_BASE_Z = BOTTOM


def build() -> Part:
    shell = Pos(0, 0, LENGTH / 2) * Box(OUT_W, OUT_W, LENGTH)
    shell -= Pos(0, 0, BOTTOM + LENGTH / 2) * Box(PATH, PATH, LENGTH)
    return shell
