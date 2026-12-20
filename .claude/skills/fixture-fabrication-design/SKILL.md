---
name: fixture-fabrication-design
description: Design a lab fixture (cuvette holder or keeper, insert, mirror/fibre mount, spacer, jig) for how it will actually be made (milling, laser cutting, 3D printing, foam tape) and for repeatable reseating, using exact-constraint locating, compliant preload and loose tolerances. Use this whenever the user asks to draft, revise or simplify a holder, socket, insert or mount, mentions an end mill, laser cutter, 3D printer, PEEK/Delrin/acrylic/PETG, glue jig, springs, foam, tolerances or "it keeps moving when I reseat it", or rejects a part as fragile or hard to make.
---

# Fixture fabrication design

Goal: the simplest part that locates the sample on the instrument's reference surfaces every time
it is reseated, made with the process the user actually has. Each process pushes the geometry in
a different direction, so pick it first and design for it.

Worked example: `cad/parts/corner_insert.py` (final) and the drafts before it in `cad/parts/`;
`cad/RETROSPECTIVE.md` lists what each process taught us.

## 1. Constraint strategy first (process-independent)

- **Locate on the instrument's reference surfaces**, the ones that define the optical axis (the
  LS 55 Al corner defines the beam), not on walls of the new part.
- **Fewest contacts that fix it.** A cuvette pressed into a corner needs two contact points on its
  rear edge (one low, one high); everything else should clear. Extra rims, pockets and fingers
  over-constrain it and make the tolerances tight.
- **Preload from a compliant element** sized for the expected spread (cuvettes 12.2-12.6, printed
  parts ±0.2): foam tape, a leaf spring, a flexure. The compliance absorbs tolerance, so the
  rigid parts can be loose.
- **Lead-ins** on every contact the sample slides past (wedge ramps ~20-25° from vertical) so it
  cams the preload open instead of catching.
- **Keep-outs:** model the optical paths (or other no-go volumes) and check every part against
  them. Contacts on a cuvette's edge stay outside the windows; contacts on its faces may not.
- After each revision, ask what is now redundant and remove it (the base and rim went once the
  insert located the cuvette).

## 2. Choose the process, then design for it

Ask which processes and materials the user has; their preference is a few simple parts glued in
a jig over one clever fragile part.

**3D printing (PETG/ASA, black)**: best for small 3D features: wedges, ramps, nubs, keyed shapes.
Orient on the largest flat face, overhangs ≤ 45°, no supports, sections ≥ ~3 perimeters. Export
a print-oriented STL alongside the in-place STEP. Fastest to iterate; print a test before tuning.

**Laser cutting (cast acrylic, black)**: 2D profiles only. Build height by stacking sheets and
solvent-welding them in a jig whose cutout is the part outline (export DXF + SVG per part, named
with sheet thickness). Avoid slender features and sharp inside corners on thin sections: they crack
(a cap with thin material at square-cut corners was rejected). Acrylic flexures: root strain
< ~0.5 %. Allow ~0.2 mm for kerf and fit. Foam and rubber are cut by hand, not on the laser.

**Milling (1/8" end mill; PEEK or Al)**: Ø3.3 reliefs at pocket corners, internal radii ≥ 1.6,
slots and gaps ≥ the cutter, no narrow pockets deeper than ~3× the cutter, plan side access.
PEEK flexures are fine, Al flexures yield (strain > 0.4 %). Thin columns (< ~10 mm²) are fragile.

**Foam tape (double-sided, soft foam, not VHB)**: mount and spring in one. Travel ≈ 25-60 %
of the free thickness (1.25 mm tape ≈ ±0.3 mm), so set the installed thickness to land the
nominal part at ~35-40 % compression and check the extremes.

## 3. Checks to add to `cad/build.py`

- interference with the existing parts and with the sample (zero, except intended contacts);
- intended contacts actually touch (`distance_to(...) < 1e-3`), e.g. wedges on the cuvette edge;
- keep-out volumes clear;
- process limits: min section, min wall, cutter-size gaps, flexure strain or foam compression
  range across the sample tolerance band;
- solid count per part (a clipped laser part may legitimately split into pieces; say so).

## 4. Report

Give the user: what each part is made of and how, the print/cut files with paths, the
contact/preload numbers over the tolerance range, what was removed as redundant, and which
measurements could still change the fit. Offer the next simplification if one is visible.
