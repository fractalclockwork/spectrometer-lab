# Vitamin B Tablet Emission Baseline (DIY Fixture)

November 6, 2026 | Series `20261106-115225` | One B6 / folic acid / B12 tablet extract (`light-red`)

> **Scope:** DIY square-bore aluminum block (Gate D still open). This is a **go/no-go usefulness check** across three emission windows — **not** the riboflavin (B2) fingerprint in [../experiments/fluorescence-home-lab.md](../experiments/fluorescence-home-lab.md) Experiment 3. Procedure: [../experiments/vitamin-b.md](../experiments/vitamin-b.md).

---

## 1. Verdict

**Mixed go.** Pyridoxine-like and weak folate-like emission are usable on this fixture. The visible B12 / red-dye window shows no emission crest near `600 nm` and correctly stops after sanity.

| Check | Result |
| --- | --- |
| Optical path / acquisition | **Yes** — 15/15 sample runs `passed`; Xe restored OFF after every scan |
| B6 window (Ex `290`, Em `340–480`) | **Go** — broad blank-subtracted band; crest ~`400 nm` (guide-edge tag at `384 nm`) |
| Folate window (Ex `360`, Em `390–560`) | **Go (weak)** — band crest `436–440 nm`; technical I ≈ `3.4k` |
| Visible window (Ex `530`, Em `560–650`) | **Stop after sanity** — falling continuum; no local max near `600 nm` |
| Detector clip / overload | **Clear** — all windows `clipped=false` (visible raw max ≈ `102k`) |
| Reseat stability | Intensity swings by factors of ~2–5×; wavelength holds better than height |

Photon path and fluorescence mode are real for the UV/blue windows. Cyanocobalamin steady-state QY ~`10^-6` makes a null visible result expected; do not treat it as a failed acquisition. Dominant practical limit remains Gate D seating.

---

## 2. Setup and conditions

| Item | Detail |
| --- | --- |
| Sample | One dietary-supplement tablet (B6, folic acid, 1000 µg B12, red dye, lactose, natural flavor, acacia); aqueous extract recorded as **`light-red`** (volume not stated — do not invent `1 tab/100 mL`) |
| Holder | Unanodized Al square-bore block; loose 12.5 mm cuvette seat (same DIY fixture as water Raman / tonic) |
| Blanks (matched water, same cuvette / orientation) | Under `data/published/vitamin-b/20261106-115225/blanks/`: B6 `freepath-20261106-114626.csv`; folate `…-122606.csv`; visible `…-133432.csv` |
| Series | `20261106-115225` — B6: 1 sanity + 3 technical + 3 reseat; folate: same; visible: 1 sanity only |
| Artifacts | Published: [`data/published/vitamin-b/20261106-115225/`](../../data/published/vitamin-b/20261106-115225/); summary `…/20261106-115225-summary.json`. Local working copy: `logs/vitamin-b/` (gitignored) |
| Software | `scripts/run_vitamin_b_serial.py`, `scripts/summarize_vitamin_b.py`, `scripts/publish_series.py` |
| Notebook | [../../notebooks/03_vitamin-b_20261106-115225.ipynb](../../notebooks/03_vitamin-b_20261106-115225.ipynb) |

Locked optics per window: B6 Ex `290` / Em `340–480` / slits `5` / `120 nm/min` / step `2`; folate Ex `360` / Em `390–560` / slits `5` / `120` / `2`; visible Ex `530` / Em `560–650` / slits `10` / `60` / `2`.

**Ops note:** The first two visible-blank attempts timed out on `$AL 560.0` (emission slew from the `435 nm` baseline). After a DUT power cycle and a `300 s` transaction timeout, the blank completed normally.

---

## 3. Aggregate results

From `summarize_vitamin_b.py --series-id 20261106-115225`. The summarizer reports the **primary-guide annotation** (max inside guide ± `15 nm`), not necessarily the unlabeled in-window crest.

### B6 (guide `370 nm`)

| Set | n | Guide-edge peak (nm) | Δ from 370 (nm) | Guide-edge I |
| --- | ---: | --- | --- | --- |
| Sanity | 1 | 384.0 | +14.0 | ~14.3k |
| Technical | 3 | 384.0 ± 0.0 | +14.0 ± 0.0 | ~14.8k ± 0.3k |
| Reseat | 3 | 384.0 ± 0.0 | +14.0 ± 0.0 | ~28.9k ± 16.0k |
| **Gate (tech + reseat)** | **6** | **384.0 ± 0.0** | **+14.0 ± 0.0** | **~21.9k ± 12.7k** |

True blank-subtracted crests (Observed max in sidecars): technical ~`400–402 nm` at ~`37.3k–37.5k`; reseat crests ~`398–416 nm` at ~`31k–76k`. The `384 nm` tag is the blue edge of the `370 ± 15` search on the rising flank of a broader band peaking near `400 nm`.

### Folate (guide `450 nm`)

| Set | n | Peak (nm) | Δ from 450 (nm) | Peak intensity |
| --- | ---: | --- | --- | --- |
| Sanity | 1 | 440.0 | −10.0 | ~3.5k |
| Technical | 3 | 437.3 ± 1.2 | −12.7 ± 1.2 | ~3.35k ± 0.09k |
| Reseat | 3 | 437.3 ± 1.2 | −12.7 ± 1.2 | ~16.5k ± 3.8k |
| **Gate (tech + reseat)** | **6** | **437.3 ± 1.0** | **−12.7 ± 1.0** | **~9.9k ± 7.6k** |

The `410 nm` water-Raman annotation sits on the rising shoulder of the same band, not a separate Raman peak. Short- and long-wavelength corrected intensity goes negative because the light-red extract absorbs more scatter than the water blank.

### Visible (guide `600 nm`)

| Set | n | Guide annotation (nm) | Δ from 600 (nm) | Notes |
| --- | ---: | --- | --- | --- |
| Sanity | 1 | 586.0 | −14.0 | Edge of `600 ± 15` on a falling continuum |
| Technical / reseat | 0 | — | — | Gate not earned |

Corrected intensity falls from ~`71k` at `560 nm` through ~`29k` at `600 nm`. The only in-window local max is a weak bump near `632 nm` (~`23k`), below the short-wavelength continuum and not a B12/dye crest at `600 nm`.

All sample runs: `clipped=false`.

---

## 4. Figures

### B6 overlay (sanity + technical + reseat)

![B6 blank-subtracted overlay](figures/vitamin-b-20261106-115225/20261106-115225-b6-overlay.png)

Broad band cresting near `400 nm`; reseats track wavelength loosely while intensity jumps with seat.

### Folate overlay

![Folate blank-subtracted overlay](figures/vitamin-b-20261106-115225/20261106-115225-folate-overlay.png)

Weak positive band near `436–440 nm`; reseat heights several× the undisturbed technicals.

### Visible sanity (stop)

![Visible blank-subtracted overlay](figures/vitamin-b-20261106-115225/20261106-115225-visible-overlay.png)

Falling continuum; no usable `600 nm` emission hump.

### Example annotated sanity plots

![B6 sanity](figures/vitamin-b-20261106-115225/vitamin-b-b6-20261106-115225.png)

![Folate sanity](figures/vitamin-b-20261106-115225/vitamin-b-folate-20261106-123859.png)

![Visible sanity](figures/vitamin-b-20261106-115225/vitamin-b-visible-20261106-134051.png)

---

## 5. Interpretation

1. **B6:** A real broad emission band on Ex `290` / Em `340–480`. It is not a clean hit on the `370 nm` pyridoxine guide — the crest sits near `400 nm`, so the summarizer’s `384 nm` edge tag understates the true peak wavelength. Undisturbed technicals repeat within ~2% in crest height; reseat height is seat-dominated.
2. **Folate:** A weak positive band near `437 nm` (~1/10 of the B6 crest when undisturbed). Candidate folic-acid assignment only — no pure-compound control. Do not assign a ~`430 nm` shoulder to B12.
3. **Visible / B12:** No emission crest near `600 nm`. A flat or continuum-only visible window is the expected outcome for cyanocobalamin at steady state and ends the survey correctly. Any red dye contribution here is also not resolved as a peaked band.
4. **Seating (Gate D):** Same theme as water Raman and tonic — technical intensity is tight; reseat intensity RSD is large. Fix the seat before quantitative intensity claims.
5. **Go/no-go:** Proceed with UV/blue fluorescence work on this fixture. Do not plan B12 detection from this tablet extract without a different assay (or a pure control and a more sensitive method).

---

## 6. Follow-ups

- [ ] Positive, repeatable cuvette seat (Gate D) before any intensity-based ranking of tablet bands.
- [ ] Record extract volume next time; optional pure pyridoxine / folic acid / dye controls.
- [ ] Optional: longer `$AL`/`$AH` timeouts in `run_freepath` so a cold emission slew to `560 nm` does not need a manual `300 s` override.
- [x] Assessment notebook: [../../notebooks/03_vitamin-b_20261106-115225.ipynb](../../notebooks/03_vitamin-b_20261106-115225.ipynb).
