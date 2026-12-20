# Retrospective: LS 55 cuvette corner insert (2026-12-19 → 12-20)

Goal at the start: CAD of the LS 55 sample tray and the current cuvette "well holder", from caliper
photos, as a reference for fold-mirror holders and a replacement cuvette socket.
Result: one 3D-printed corner insert (`parts/corner_insert.py`), taped into the existing block's
rear corner with 1.25 mm double-sided foam tape, two wedge nubs pressing the cuvette into the Al
corner on the beam datum. Along the way we found that every earlier measurement had the cuvette
~2.6 mm per axis off the beam (improvised HDPE cup + gaffer tape).

## Design path (what we drew, in order)

| # | Design | Fate | Why |
|---|---|---|---|
| 1 | Full-height machined socket | dropped | looked like the existing block; intent was a "cup" |
| 2 | Factory L2250140 draft (from the User's Guide) | reference | showed the pressure-bar-into-corner idea, read too late |
| 3 | Standard 4-window holder; QA36-style compact holder | parked | good off-the-shelf comparisons, not what was needed |
| 4 | Printed keeper (base + top collar, flexure fingers) | superseded | fingers stiff/fragile; two pieces |
| 5 | One-piece machined PEEK carrier | rejected | thin corner column, hard to machine, fragile |
| 6 | Laser-cut stack: base + rim + cap with in-plane spring arms | cap rejected | thin material at square-cut inside corners breaks |
| 7 | Base stack + foam pad in the corner | rejected | nothing holds the foam |
| 8 | Triangular corner insert (user's insight: floor corner cut through = factory clue) | refined | right idea |
| 9 | Floating insert, foam on its back faces, two nubs | refined | user: foam as springs → loose tolerances |
| 10 | Wedge nubs, foam tape mounts it, insert only, printed | **final** | base and rim made redundant by two-point contact |

## What went well

- **Code-first CAD with checks.** build123d + `build.py` PASS/FAIL checks (interference, light paths,
  section sizes, foam compression) caught real problems: a chamfer modelled 1 mm short, a clockwise
  polygon extruding downward, foam sitting 0.4 mm in a window path, flexure fingers at 13 N.
- **One datum.** Defining the beam by the best-measured features (the fibre-port bores: 23.51 /
  18.13 + Ø7.91) and referencing every part to it. Every draft could be checked against it.
- **Light-path keep-out as a check**, not a judgement call: window prisms from bracket to cuvette,
  intersected with every part.
- **The user's physical intuition** drove the big steps: "it's a short cup", "the corner is cut
  through to the bottom", "foam as springs on the back faces", "wedges so it doesn't catch".
- **Exact constraint won.** Datum faces (the Al corner) + two contact points + compliant preload
  made the part small, forgiving (12.2–12.6 cuvettes, ±0.3 mm placement) and repeatable on reseating.
- **Viewer screenshots** (`ocp_viewer.save_screenshot`) to verify before reporting.

## What didn't

- **Design intent came last.** We drafted five holders before reading what the factory part does.
  The User's Guide already said: Delrin base, pressure bar pushing the cuvette into the mirrored
  front corner, beam 13.5 above the cuvette base. A photo of the factory arrangement (Fig. 17/24/25,
  LS 50B guide) would have pointed straight at the corner insert.
- **Improvised parts hid the intent.** The HDPE cup and gaffer tape looked like part of the fixture;
  the cup centred the cuvette off the beam. Ask early: "which of these parts are original?"
- **Clue features noticed late:** the floor corner cut through to the bottom, the magnet beside
  the port, through-tapped holes. Each was a hint about how the original worked.
- **Key dimensions stayed estimates** for the whole session: floor 7.55 vs 6.15, chamfer 8 (photo),
  bracket thickness, bend radius. A short "measure these 4 things" list early would have firmed
  up every later design.
- **Over-engineering for the process:** integral PEEK flexures, a 4.6 mm² column, in-plane acrylic
  springs. Each was "clever" and each was fragile or hard to make.
- **Loose tolerances masked errors:** the envelope check used ±0.6 mm and hid a 0.37 mm mismatch.
- **Misreads of intent:** insert vs replacement, socket vs cup. Restate the goal in one line and
  confirm before drawing.
- **Housekeeping:** a glob `rm` of build outputs was blocked; delete stale files by explicit name.

## Manufacturing lessons (each process changed the design)

- **Milling (1/8" end mill):** Ø3.3 corner reliefs; internal radii ≥ 1.6; slots ≥ the cutter;
  narrow pockets deeper than ~3× the cutter are impractical; plan side access. PEEK flexures are
  fine, Al flexures yield.
- **Laser cutting (acrylic):** 2D only, so build stacks and solvent-weld them in a jig whose cutout
  is the part outline. Thin material at sharp inside corners cracks; radius inside corners or avoid
  slender features. Acrylic flexures need strain < ~0.5 %. Allow ~0.2 mm for kerf/fit. Clipping
  can split a part into pieces; the jig still locates them.
- **3D printing:** best for small 3D features (wedges, lead-in ramps, nubs). Lay the part on its
  largest flat face, keep overhangs ≤ 45°, no supports, sections ≥ ~3 perimeters thick.
- **Foam tape:** a mount and a spring in one; thickness sets the travel (1.25 mm tape ≈ ±0.3 mm).
  Soft foam, not VHB.

## Tolerance / reseating lessons

- Locate on **reference surfaces** of the instrument (here the Al corner, which defines the beam),
  never on the fixture's own pocket walls.
- Use the **fewest contacts** that fix the part (two wedges on one edge here); everything else clears.
- Get preload from a **compliant element** sized for the expected spread, not from tight fits.
- Add **lead-ins** (ramps ~20–25° from vertical) so the sample cams the preload open as it goes in.
- Remove redundant constraints (the rim and base became unnecessary once the insert located the cuvette).
