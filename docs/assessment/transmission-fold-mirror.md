# Transmission Fold-Mirror Configuration (DIY Fixture)

November 9, 2026 | Design notes + alignment procedure | Geometry tag `transmission_2w_mirror`

> **Scope:** In-compartment transmittance \(T(\lambda)\) and absorbance \(A(\lambda)\) for IFE inputs and DIY absorbance surveys on the salvaged LS 55. This is **not** a UV–Vis spectrophotometer replacement. First-surface mirrors are **on order**; Gate D (square-bore seat) remains open. Roadmap: [../software/features-and-roadmap.md](../software/features-and-roadmap.md) Stage 4+. Host math already exists in [`ls55/review.py`](../../ls55/review.py) (`compute_transmission_absorbance`).

> **Safety exception:** Routine policy is excitation shutter OFF (`$ES 1`) before opening the compartment. The alignment procedure below **explicitly allows** brief door-open visual card spotting with Xe ON (`$ES 0`) while wearing welding glasses. That exception applies only during the numbered alignment steps — not during sample load / unload or idle work.

---

## 1. Purpose

The LS 55 is a right-angle fluorescence instrument. It has no sample-beam absorbance channel over RS-232. The internal reference photodiode supports excitation correction (`$CX`), not \(I/I_0\) through the cuvette.

To measure transmission in the compartment we keep the cuvette in the existing square-bore seat and **redirect the emission path** with fold mirrors so light that has passed through the sample reaches the emission monochromator. With Ex = Em (\(\Delta\lambda = 0\)):

\[
T(\lambda)=\frac{I(\lambda)}{I_0(\lambda)},\qquad A(\lambda)=-\log_{10} T(\lambda)
\]

Primary uses: IFE flags for fluorescence dilution work; qualitative / semi-quantitative \(A(\lambda)\) surveys (e.g. colored tablet extracts). Do not claim brochure UV–Vis accuracy until the seat is secured and this alignment pass criteria are met.

---

## 2. Optical configuration

### 2.1 Geometry

| Item | Detail |
| --- | --- |
| Cuvette seat | Existing Al square-bore block (~17 mm square × 42 mm deep; windows 24.81 mm H × 9.82 mm V; ~9 mm vertical beam height) — [../issues/known-issues-and-limitations.md](../issues/known-issues-and-limitations.md) §5 |
| Sample | 4-window UV quartz, 12.5 mm exterior, 10 mm path; clear faces on the **through** axis |
| Excitation path | Unchanged: Ex mono → through cuvette (same seat as fluorescence) |
| Emission path (mirrors in) | Through-sample beam → fold mirror 1 → fold mirror 2 → Em mono → PMT |
| Emission path (mirrors out) | Native right-angle fluorescence collection (when fold fixtures are removed) |
| Sidecar / metadata | `optical_path_config` / geometry = `transmission_2w_mirror` |

While the fold mirrors are seated, the native 90° fluorescence collection path is unavailable or blocked. Remove or stow the fold fixtures before returning to `right_angle_4w` fluorescence work.

### 2.2 Ray path (schematic)

```
Xe → Ex mono → [square-bore window] → cuvette (10 mm path)
       → [exit window] → Fold1 (Al block + set screws)
       → Fold2 (Al block + set screws) → Em mono → PMT
```

Exact fold angles, clearances to the door, and Em entrance offset are **TBD** until the first-surface mirrors arrive and a dry-fit is measured in the compartment. Record coating, substrate, and clear aperture in this section when parts land.

### 2.3 Wavelength program (measurement, not alignment)

- Prefer **synchronous scan with \(\Delta\lambda = 0\)** (Ex and Em tracked together), or stepped `$GM λ,λ` + `$RD` at each point.
- Matched solvent blank \(I_0(\lambda)\) then sample \(I(\lambda)\); same cuvette orientation, slits, speed, `$FW`, and `$PV`.
- Optional dark (`$ES 1`) for floor / stray.
- Host: `compute_transmission_absorbance` (already implemented). No RS-232 \(A\) or \(\%T\) output.

---

## 3. Mechanical mounts

Each first-surface mirror mounts on its **own aluminum block**:

| Requirement | Intent |
| --- | --- |
| First-surface orientation | Coating faces the beam (do not use second-surface glass for UV/VIS fold work) |
| Tip / tilt set screws | Steer the reflected spot onto the next optic / Em entrance |
| Axial adjust (if block allows) | Fine path-length / hit-point without remounting |
| Clear aperture | Leave the through-axis and fold clear of screw heads and block edges |
| Fixture interface | Blocks fasten to the accessory platform and/or square-bore exterior mounting holes; exact hole pattern TBD after dry-fit |
| Lock after align | Tighten lock screws so walk-off stays within pass criteria |

Do not epoxy the mirror face. Prefer mechanical clamp or edge retention so mirrors can be swapped when the on-order parts arrive or if a coating is damaged.

---

## 4. Parts status

| Item | Status |
| --- | --- |
| First-surface fold mirrors | **On order** |
| Al set-screw mirror blocks | Design intent recorded; machining TBD |
| Square-bore cuvette block | Measured; **unsecured** (Gate D open) |
| Sync / transmission CLI | Not implemented this pass (Stage 4+) |

---

## 5. Dynamic range notes

Through-beam intensity is often far higher than fluorescence. Before closed-door `$RD` or scans:

- Start with narrow calibrated slits (down toward **2.5 nm**)
- Prefer `$FW 8` (~1% T) until the spot is confirmed on the Em path; then open toward `$FW 7` (clear) only if intensity is weak
- Watch for ASCII clip `999999` and `$PT 0107`; lower `$PV` if not in auto, or keep `$FW 8`

---

## 6. Alignment / calibration procedure

**Exception to resting shutter policy:** Steps marked **Xe ON / door open** are allowed only for this procedure, with welding glasses, and only for the minimum time needed to see the card and adjust set screws.

### 6.1 Safety rules

1. Wear **welding glasses** for any visual spotting while `$ES 0`.
2. Open the door only long enough to place the card, see the spot, and tweak set screws. No unsupervised shutter-ON with the door open.
3. Any break, tool change, or lingering work → `$ES 1` and **verify readback** before leaving the door open or removing PPE.
4. Align at a **visible** Ex = Em wavelength (~500–550 nm). Do not door-open-align at deep UV.
5. Never put a face or unprotected eye into the beam path. Use a card / paper target on a stick or held out of the beam axis.
6. Confirm `$ES 1` before walking away. Idle resting state remains Xe OFF (`scripts/kill_xe.py` or dashboard Xe OFF).
7. Before closed-door PMT checks, attenuate (`$FW 8`, narrow slits) so the first `$RD` does not overload the detector.

### 6.2 Phases

| Phase | Door | `$ES` | Action |
| --- | --- | --- | --- |
| Prep | Closed | `1` verified | Kill Xe; install fold blocks + empty or solvent-filled cuvette; set Ex = Em to ~500–550 nm; narrow slits; `$FW 7` or `8`; welding glasses ready |
| Coarse align | **Open briefly** | **`0` (ON)** | Card-spot Fold1, Fold2, then Em entrance; adjust set screws; minimize open time |
| Safe pause | Closed, or Xe OFF first | `1` before lingering | `$ES 1` + readback before any extended open-door work |
| Fine check | Closed | `0` | Optional `$RD` (or short equal-λ read) vs dark to confirm light on PMT |
| Rest | Closed | `1` | Always end Xe OFF; log set-screw notes / turns |

### 6.3 Numbered steps

1. **Secure the area.** Close the compartment door. Run `uv run python scripts/kill_xe.py` (or `$ES 1`) and confirm readback `1`. Put welding glasses within reach.
2. **Install hardware with Xe OFF.** Seat the fold-mirror Al blocks and a 4-window cuvette (empty or distilled water) in the square-bore. Close the door. Verify door can close fully with fixtures in place (Gate D clearance check).
3. **Stage optics (door closed, Xe OFF).** Set `$GM` so Ex = Em at a visible wavelength (e.g. `530.0,530.0`). Set narrow slits (e.g. `2.5` nm). Set `$FW 8` (1% T) for the first light-on checks. Leave `$CX` as used for later measurement work (power-on default is `1`).
4. **Don welding glasses.** Open the shutter: `$ES 0`, confirm readback `0`.
5. **Brief door-open card spotting.** Open the door only as needed. Place a white card in the path after the cuvette exit, then after Fold1, then after Fold2, then at the Em entrance. Adjust tip/tilt set screws so the spot walks onto the next optic. Close the door between long adjustments when practical.
6. **Kill Xe before lingering.** If alignment stalls or tools must change hands: close door or at least command `$ES 1`, verify `1`, then continue mechanical work.
7. **Closed-door intensity check.** With door shut, `$ES 0`, run `$RD` (or a short equal-λ acquire) and compare to a dark (`$ES 1`) reading. Intensity should rise clearly above dark without clipping. If clipped, keep `$FW 8` or narrow slits further.
8. **Lock and re-check.** Tighten lock screws; repeat a closed-door `$RD` to confirm no walk-off.
9. **Rest.** `$ES 1`, verify OFF. Record wavelength, slits, `$FW`, approximate set-screw positions, and whether pass criteria were met.

### 6.4 Pass criteria (first arrival)

- [ ] Visual spot reaches the Em entrance window with fold mirrors locked.
- [ ] Closed-door `$RD` at Ex = Em is well above dark.
- [ ] No ADC clip / `$PT 0107` at the attenuated start settings.
- [ ] After lock-down, intensity does not walk off beyond a rough re-spot (document a second `$RD`).
- [ ] Door closes fully with fixtures and cuvette seated.

Fail any box → leave geometry tagged experimental; do not claim quantitative \(A(\lambda)\).

---

## 7. Measurement sketch (after alignment pass)

Docs-only sketch — no CLI in this pass:

1. Geometry metadata: `transmission_2w_mirror`.
2. Acquire matched solvent \(I_0(\lambda)\) (Ex = Em program).
3. Acquire sample \(I(\lambda)\) with identical optics.
4. Host: \(T = I/I_0\), \(A = -\log_{10} T\) via `compute_transmission_absorbance`.
5. Flag IFE risk when \(A \gtrsim 0.05\)–\(0.10\) in a 10 mm path (see roadmap IFE note).

---

## 8. Follow-ups

- [ ] Receive first-surface mirrors; record coating / size / clear aperture here.
- [ ] Machine Al set-screw blocks; dry-fit; update ray-path dimensions.
- [ ] Secure square-bore block (Gate D) before quantitative \(A(\lambda)\).
- [ ] Implement Stage 4+ sync / stepped equal-λ transmission runner.
- [ ] Re-run alignment pass criteria and archive a short \(I_0\) / water check series.
