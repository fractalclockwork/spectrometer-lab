# Holder Stray Light and Material Fluorescence: Run Plan

December 20, 2026 | Plan, not yet run | Well block + corner insert, quartz cuvette A, distilled water

> **Question:** Does the bare Al front corner of the well block hurt or help? Do the black parts we
> added (fabric liner, printed insert, foam tape) fluoresce? Decide from data whether to black out
> the Al, keep it bare, or fit real return mirrors there. Background on why the block is bare:
> the factory `L2250140` puts its return/emission mirrors in this same front corner
> ([../../cad/reference/factory_L2250140/README.md](../../cad/reference/factory_L2250140/README.md)).
> The ports send both beam axes out through Ø7.91 holes, and the black bracket faces the instrument windows.
> Literature: [../reference/holder-stray-light-literature.md](../reference/holder-stray-light-literature.md).

---

## 1. What we expect, and what would change our minds

| Hypothesis | Predicts | Consequence |
| --- | --- | --- |
| H1: bare Al acts as a weak diffuse return mirror | Covering the inner Al faces with matte black **lowers** Raman ΔI and barely changes the 450 nm background | Keep the Al bare; real mirrors later (§6, C3) |
| H2: bare Al adds stray light | Covering it **lowers** B450 and the scatter wing W365 and leaves ΔI unchanged | Black out the Al faces (thin foil or anodize, after the material screen) |
| H3: the open ports leak or reflect | Capping the ports from outside changes B450 or W365 | Keep the port caps black, or put mirrors behind the ports |
| H4: added black parts fluoresce | Coupons give emission above the empty cuvette at 400–500 nm (optical brighteners: Ex 340–370, Em 420–470) | Replace the material and keep it out of the beam and view |

Blank subtraction does not settle this. It removes the mean background, but not the shot noise
on it, not reseat-to-reseat changes, and not sample-dependent scatter (turbid or absorbing samples).
So the background level matters even with matched blanks.

---

## 2. Prerequisites

- Corner insert installed, cuvette seats in the Al corner on the beam datum
  ([../../cad/RETROSPECTIVE.md](../../cad/RETROSPECTIVE.md)). Block fastened to the tray (slot pair C).
- **Confirm before the run:** the "as used" configuration is the corner insert **without** the
  fabric liner. If the liner stays, swap C0 and C4 below.
- Stage 2 / Gate C passed. Use the Pi IOP or the CLI recipe in [water-raman.md](water-raman.md) §10.
- Cuvette **A** (the tighter reseat in the 2026-12-03 series), orientation mark on the frosted band
  toward the door. Same cuvette all session.
- Fresh distilled water (sealed bottle if possible; condensate water had a continuum).
- Lamp on ≥ 30 min before the first scan.
- Clean the Al corner, insert and cuvette exterior with isopropanol and lint-free wipes; no bare fingers on optical faces (contaminant fluorescence on reflective surfaces is amplified).

### Materials

| Item | Use | Note |
| --- | --- | --- |
| Matte black Al foil tape (e.g. Thorlabs black foil tape; check thickness ~0.1 mm) | C1: cover the inner Al faces | Cut Ø8 holes at the ports. 0.1 mm shifts the cuvette ~0.1 mm per axis: negligible vs the 9 mm beam |
| Black flock paper or matte black card | C2: cap both ports from **outside** | Thickness irrelevant outside |
| Flat shiny reflector (first-surface mirror offcut, or polished Al disc) | C3 (optional): behind the ports, return-mirror proxy | Only if a mirror is to hand |
| Coupons ~5 × 30 mm | §5 material screen | Black PETG/ASA (insert filament), fabric liner, foam tape, black foil tape, flock, bare Al offcut, white cup (old) |

---

## 3. Method (locked)

Same optics as the 2026-12-03 new-holder series so results compare directly, with the Em window
widened to reach the spec background point (450 nm) and the scatter wing (365 nm).

| Parameter | Value |
| --- | ---: |
| Ex | `350.0 nm` |
| Em | `365–470 nm` |
| Slits Ex / Em | `5 / 5 nm` |
| Step | `1 nm` |
| Speed | `120 nm/min` (~1 min per scan) |
| Guide peak | `397 nm` |

### Metrics (from the raw `sample_on` column; dark is already subtracted by the runner)

| Metric | Definition | Tells us |
| --- | --- | --- |
| ΔI | Wing-continuum residual at ~397 nm (wings 380–386, 410–420), `ls55.review.compute_wing_continuum_residual` | Raman signal reaching the PMT (return-mirror effect) |
| A_R | Integrated Raman area, 380–420 nm minus the linear wing baseline (Raman units, Lawaetz & Stedmon 2009) | Same as ΔI, less sensitive to peak shape; comparable across sessions |
| B450 | Mean raw water signal, 445–455 nm | Background: stray + fluorescence (the spec's background point) |
| R | (S397 − B450) / B450 | Contrast; independent of noise model, primary decision metric |
| W365 | Raw water signal at 365 nm | Rayleigh / Ex scatter wing reaching Em |
| Contrast SNR | `ls55.review.compute_contrast_snr` | Comparable with the 2026-12-03 report |
| E397, E450 | Empty seated cuvette, raw, at 397 and 450 nm | Holder + cuvette floor without water |
| F397, F450 | Freepath (no cuvette, holder in place), raw | Holder-only floor |

---

## 4. Configurations and order

| ID | Al inner faces | Ports (outside) | Retention | Purpose |
| --- | --- | --- | --- | --- |
| **C0** | bare | open | corner insert | Reference ("as used"); repeated for drift |
| **C1** | black foil (holes at ports) | open | corner insert | H1 vs H2 |
| **C2** | bare | black caps | corner insert | H3 |
| **C3** (optional) | bare | shiny reflector, facing in | corner insert | Return-mirror proxy; upper bound on mirror gain |
| **C4** | bare | open | fabric liner, no insert | Liner vs insert; legacy comparison |

Series ids: `SERIES=<stamp>-stray-C<n>`. Log each configuration change (time, what moved) in the
session notes; the runner sidecar does not know the holder configuration.

### Session order (≈ 1.5 h)

Do all dry scans first so the cuvette never needs drying mid-session.

**Block A: dry (cuvette empty, capped)**

For each configuration in the order C0, C2, C1, C3, C4, C0:
1. Freepath, no cuvette (`run_freepath_serial.py`) → F397, F450.
2. Empty cuvette seated, door closed (`run_freepath_serial.py`, `--log-dir logs/empty-cuvette`) → E397, E450.

**Block B: wet (fill once, cap, keep the same fill all session)**

1. C0: 3 reseats (lift out, reseat, close door, scan).
2. C2, C1: 3 reseats each.
3. C0: 3 reseats (mid-session drift check).
4. C3 (optional), C4: 3 reseats each.
5. C0: 3 reseats (end drift check).

Water runs use `run_water_raman_serial.py --replicate-kind reseat` with `--blank` set to that
configuration's empty-cuvette CSV, so the corrected column matches the 2026-12-03 method; the
decision uses the raw column. Check the cuvette for bubbles at every reseat.

```bash
PORT=/tmp/ls55-bridge   # or the Pi IOP; see water-raman.md §10
COMMON="--port $PORT --stage2-pass --baud 9600 --ex 350 --em-lo 365 --em-hi 470 --slit 5 --interval 1 --speed 120"

# Block A, per configuration
uv run python scripts/with_reach_lease.py -- \
  uv run python scripts/run_freepath_serial.py $COMMON --compartment-closed --log-dir logs/holder-stray/freepath
uv run python scripts/with_reach_lease.py -- \
  uv run python scripts/run_freepath_serial.py $COMMON --compartment-closed --log-dir logs/holder-stray/empty-cuvette

# Block B, per reseat
uv run python scripts/with_reach_lease.py -- \
  uv run python scripts/run_water_raman_serial.py $COMMON --sample-loaded \
    --blank logs/holder-stray/empty-cuvette/freepath-<stamp>.csv \
    --replicate-kind reseat --series-id "$SERIES" --log-dir logs/holder-stray/water
```

Scan count: 12 dry + 21–24 wet ≈ 35 scans.

---

## 5. Material fluorescence screen (separate, ~20 min)

Run after Block B or in a separate session. Empty dry cuvette seated in C0. Place one coupon
**inside** the cuvette, flat against the cuvette wall farthest from the Em window (on the Em view axis), at
beam height (centre ~13.5 mm above the cuvette's inside floor, beam ~9 mm tall). One emission scan per coupon:

| Scan | Ex | Em | Slits |
| --- | ---: | --- | --- |
| Main | `350 nm` | `365–600 nm` | `5 / 5` |
| UV (optional) | `280 nm` | `295–600 nm` | `5 / 5` |

Order: empty cuvette, bare Al, each coupon, empty cuvette again. If a scan overloads, repeat that
coupon at `2.5 / 2.5` slits together with the empty cuvette at the same slits.

Pass: coupon spectrum within 2× of the empty cuvette at 400–500 nm. Any broad band at 420–470 nm
on Ex 350 is likely an optical brightener: that material must not be in the beam or the Em view.

---

## 6. Decision rules

Use the 9 C0 reseats to set the noise: σ(R), σ(ΔI), σ(B450) across C0. An effect counts if the
configuration mean differs from the C0 mean by more than **2σ of C0** and the C0 drift
(start → middle → end) is smaller than that difference. If not, add 3 more reseats for that
configuration before deciding.

| Result | Action |
| --- | --- |
| C1 lowers B450 and W365, ΔI unchanged | Black out the inner Al faces (foil now; anodize or black insert later, after §5 clears the finish) |
| C1 lowers ΔI by about as much as B450 (R unchanged) | Al is acting as a return mirror: keep it bare |
| C3 raises ΔI clearly (> 1.3×) and R does not fall | Prioritize real return mirrors in the front corner; factory gain is ~2.5× |
| C2 changes anything | Keep the ports capped black from outside when not in use |
| C4 has higher B450 than C0 or §5 flags the liner | Retire the liner |
| §5 flags the insert filament or foam tape | Reprint in another black material, or move the part out of the Em view |

---

## 7. Outputs

- Working data: `logs/holder-stray/` (gitignored). Publish with `scripts/publish_series.py` once closed.
- Analysis: a small `scripts/summarize_holder_stray.py` (to be written after the run) reading the CSVs, computing §3
  metrics per configuration, and plotting R, ΔI, B450, W365 by configuration with the C0 drift points.
- Write-up: `docs/assessment/holder-stray-light-<date>.md`, using the 2026-12-03 report layout.
- Update [../issues/known-issues-and-limitations.md](../issues/known-issues-and-limitations.md) §5 with the decision.
