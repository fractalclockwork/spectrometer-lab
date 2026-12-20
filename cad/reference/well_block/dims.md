# ls55_sample_fixture dimensions — DRAFT (not locked)

Sources (2026-12-19), all in `spectrometer-lab/tmp/`:
- `sample_holder_tray/IMG_8340–8365.HEIC` — first pass (tray + block envelope)
- `supplement_holder_tray/IMG_8362–8414.HEIC` — block taken apart, mount face, ports, bracket, cuvette, installed views
- Prior record of the same block: `spectrometer-lab/docs/issues/known-issues-and-limitations.md` §5
  (bore ~17 sq × 42 deep; windows 24.81 H × 9.82 V; side ports ~8 / ~3 mm)

Units: mm. Status: **M** caliper · **D** derived · **P** photo estimate · **?** missing · **C** to confirm

## Design use

This block is the **current well insert**. It is the reference for (1) fold-mirror holders and
(2) a **new machined socket (black PEEK or Al) that replaces it** and holds the cuvette directly
(decided 2026-12-19). The socket reuses the tray mount (slot pair C, 2 × M4? at 20 C–C) and must put
the cuvette centre and beam axis where this block puts them.

## Construction (from 8398–8405)

| Part | Description |
| --- | --- |
| Al body | L-section bar with a solid base; two thick walls form two sides of the well. Outer faces of the L carry the side ports + tapped hole patterns |
| Black bracket | Formed sheet, L-section, closes the other two sides of the well; screwed to the Al body with button-head screws; each leg has a rectangular optical window |
| Fabric liner | Black L-folded fabric between bracket and cuvette — compliant pad that pushes the cuvette into the Al corner (only retention; nothing spring-loaded) |
| White cup | Square plastic (PTFE/acetal?) cup at the bottom of the well; cuvette stands in it |
| Mount face | Bottom face of the Al body (two tapped holes, 20 C–C), corner chamfered where the bracket wraps |

## Envelope

| Label | Meaning | Value | Status | Photo |
| --- | --- | --- | --- | --- |
| a | width incl. bracket | 29.25 | M | 8358 |
| b | depth incl. bracket | ≈29.4 | M (decimals faint); D: 12.47+7.91+9.01 = 29.39 | 8359 |
| h | height (cuvette axis) | 49.55 | M; D: 18.13+7.91+23.51 = 49.55 | 8361 |
| a_al | Al body, one direction | 27.74 | M | 8404 |
| b_al | Al body, other direction | 27.42 | M | 8405 |
| w1 | Al wall thickness (thick) | 10.05 | M | 8357 |
| w2 | Al wall thickness (thin) | 6.15 | M | 8406 |
| — | bore (well) plan | ~17 square | prior §5 | — |
| — | bore depth from top | 42 | prior §5 — to white-cup floor or Al floor? **C** | — |

## Side ports (beam axis) — on the two Al outer faces

| Label | Meaning | Value | Status | Photo |
| --- | --- | --- | --- | --- |
| dp | port Ø (both faces) | **7.91** | M | 8382 |
| zp | port centre above the **bottom** | **27.47** (= 23.51 + 7.91/2) | D (corrected 2026-12-19: 18.13 is to the top) | 8381, 8387 |
| zp' | port centre below the top | 22.09 (= 18.13 + 7.91/2) | D | 8380, 8386 |
| yA | face A port centre from side edges | 16.43 / 12.96 | D (12.47, 9.01 + r) | 8378, 8379 |
| yB | face B port centre from side edges | 16.24 / 13.17 | D (12.28, 9.22 + r) | 8384, 8385 |
| — | hole patterns around ports | face A: 6 tapped; face B: 4 tapped (fiber-adapter style) | P | 8360, 8361 |

Both port axes lie in one plane at **zp = 27.47 above the mount face** (user correction),
and their intersection is the intended cuvette centre. With the cuvette pressed into the Al corner:
w1 + 12.5/2 = 16.30 ≈ 16.3 (matches yA/yB 16.2–16.4); w2 + 6.25 = 12.40 (vs 12.96 / 13.17 → ≈0.6–0.8 gap).

## Black bracket windows

| Label | Meaning | Value | Status | Photo |
| --- | --- | --- | --- | --- |
| ww | window width (horizontal) | 24.88 (prior 24.81) | M | 8396 |
| wh | window height (vertical) | 9.87 (prior 9.82) | M | 8397 |
| — | window edge to block ends | 15.01 / 24.94 (sum + wh = 49.82 → bracket ≈ 49.8 long?) | M, **C** which end | 8390, 8391 |
| — | other readings on bracket face | 9.86, 9.59, 11.35, 11.x, 8.31, 7.88 | M, meaning **C** | 8389, 8392–8395, 8383 |

## Mount face (bottom) — interpretation open

| Label | Meaning | Value | Status | Photo |
| --- | --- | --- | --- | --- |
| p | hole C–C | **20.00** | D (23.15 / 16.84) | 8342, 8343 |
| d | hole Ø (tapped) | 3.16 minor | D | — |
| — | screw shank | 4.00 (4.09 second reading) → **M4** | M | 8371, 8370 |
| e1 | hole edge to the edge shared with a port face | 3.70 / 3.74 | M | 8368, 8369 |
| — | other hole-to-edge readings | 8.86, 8.92, 17.96, 17.61, 7.75, 7.64, 31.86 | M, geometry **C** | 8366–8377 |

These readings do not close into one consistent layout on a 27.7 × 27.4 face — need a square-on photo
with a ruler (see open items).

## Cuvette

| Label | Meaning | Value | Status | Photo |
| --- | --- | --- | --- | --- |
| cw | outside width | 12.32 (both faces ≈12.3) | M | 8362, 8363 |
| cl | length | 45.01 | M | 8364 |
| pw | polished window height | 36.05 | M (user) | 8365 |
| p0 | window start above cuvette bottom | ≈2 (1.96) | M | 8408 |
| — | frosted band at top | 8.02 | M | 8407 |

## Instrument context (8409–8414)

Tray installs with the main leg **horizontal** (studs up), flange hanging down at the front; the block
stands on the main leg over slot pair C. The compartment's two optical windows are at the rear in a V (P).
How the block's faces are aimed relative to that V, and how the 20 mm screw pair sits in the ±45° slots, is **C**.
Excitation enters on the left, exits on the right (user).

## User answers + supplement_2 / supplement_3 (2026-12-19)

- Mount holes are in the **bottom** face of the Al body; port centre zp = **27.47 above the bottom** (corrected: the 18.13 reading is to the top).
- Measurement convention for every paired reading: the **shorter** value is to the **top** or **toward the instrument**
  (rear windows); the **longer** value is toward the **door** (front) or the **bottom**.
  → port faces: 12.47 / 12.28 is the instrument side, 16.4 / 16.2 the door side.
  → bracket window: 9.59 (8392) to the top, 15.01 to the bottom, height 24.88 → centre 27.45 above the bottom = port centre.
- Bore depth 42 is to the **Al floor** → floor ≈ 49.55 − 42 = 7.55 thick; beam 27.47 − 7.55 = **19.9 above the Al floor**.
  The white cup is not part of the design (to be replaced).
- Bottom face (8416, 8417, ruler in plane): the two M4 holes lie on a line **parallel to the chamfer**, near the two
  Al outer (port) faces, ≈5 mm in from each (photo estimate, refine by photogrammetry).
- Placement (8418–8422): block stands on the tray at slot pair C with its Al corner (port faces) toward the door and
  the black bracket's windows facing the two rear instrument windows in the V; port faces at ±45° to the tray edge.
