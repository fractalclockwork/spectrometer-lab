---
name: fixture-reverse-engineering
description: Reverse-engineer an existing instrument fixture (cuvette holder, sample tray, mirror or fibre mount, accessory block) into build123d CAD from caliper photos and vendor documentation, and find out how the original was meant to work before designing a replacement. Use this whenever the user shares measurement photos of a lab part, asks to model, redraw or replace a holder/mount/fixture in the spectrometer or another instrument, asks "how did the factory part work", or wants a new part that must fit an existing one, even if they only say "draft a holder" or "make a CAD of this".
---

# Fixture reverse-engineering

Goal: a CAD model of an existing fixture that is trustworthy where it matters (the optical/mechanical
datums) and honest about what is guessed, plus an understanding of the original design intent,
before any replacement is drawn.

The worked example is `cad/` in this repo (LS 55 well block, tray, corner insert); read
`cad/RETROSPECTIVE.md` for what went right and wrong there.

## 1. Find the design intent first

Before drawing a replacement, find out what the factory part does. In the LS 55 case five
holders were drafted before anyone read the User's Guide, which already described the answer
(a pressure bar pushing the cuvette into a mirrored front corner).

- Look in the repo's vendor docs first (`docs/vendor/`), then the vendor's other models: sibling
  instruments usually share accessories (LS 45/50/50B/55 share the tray and holders), and their
  manuals have different photos. Extract figures with `pdfimages`/`pdftoppm` and save them under
  `cad/reference/<part>/` with a README noting page and figure numbers.
- Search part numbers, used-equipment listings and third-party equivalents for photos of the
  original. The Wayback Machine and big dealers often block automated fetches; don't loop on them.
- Ask the user early: **which parts are original and which were improvised?** Tape, hand-made
  cups and shims look like part of the fixture and can hide the intent (the LS 55 cup put the
  cuvette 2.6 mm off the beam for every past measurement).
- Treat odd features as clues and ask about them: a corner cut through to the bottom, a magnet
  beside a port, through-tapped holes, unused holes on a top face. Each one says how something
  else used to attach or press.

Restate the goal in one line ("a short drop-in cup that holds the cuvette in the corner", not
"a holder") and confirm it before drawing. Misreading intent cost the most time.

## 2. Datums before details

- Pick the best-measured features as the datum, usually bores or ports that define an optical
  axis (the LS 55 beam = crossing of the two fibre-port axes: 23.51 from the bottom + Ø7.91/2).
  Reference every derived part to that datum, not to estimated outlines.
- Record the user's caliper-reading conventions (here: the shorter reading is toward the top or
  the instrument, the longer toward the door or the bottom) in the part's `dims.md`.
- Tag every value: **M** measured, **D** derived, **P** photo estimate, **?** assumed. Keep the tags
  in the code comments and in `reference/<part>/dims.md`.

## 3. Ask for the few measurements that matter

After a first pass, list the 3-6 dimensions that drive every later design (in the LS 55 case:
floor thickness, rear-corner chamfer, bracket thickness, bend radius, mount-hole positions) and ask
for them in one message, with which photo/feature each refers to. Photo estimates carried
through a whole session undermine every derived part.

## 4. Build it as code with checks

Use the repo's build123d project in `cad/` (standalone uv project; never add it as a workspace
member of the root `pyproject.toml`). For each part:

- a module in `cad/parts/` with constants at the top (tagged M/D/P/?), a `build()` and a `report()`;
- checks in `build.py` that print PASS/FAIL: valid single solids, interference with neighbours,
  datum agreement from independent readings, **keep-out volumes** (e.g. light paths: each window
  extruded to the sample face, intersected with every part), section sizes, spring/foam ranges.
  Keep tolerances tight (≤ 0.1 mm); a ±0.6 mm check hid a 0.37 mm mismatch;
- `show.py <variant>` for the OCP viewer; verify with `ocp_viewer.save_screenshot` before reporting.

Common build123d traps seen here: a clockwise `Polygon` extrudes downward (list vertices CCW);
`Location * Vector` fails (use `(loc * Pos(...)).position`); `intersect()` returns a ShapeList
(sum `.solids()` volumes); a chamfer cut drawn with "+1" overshoot points silently changes the leg.

## 5. Report

Say what is measured vs estimated, list the open measurements, and give the viewer command.
Delete stale output files by explicit name, not with a glob.

When the next step is designing the replacement, use the `fixture-fabrication-design` skill.
