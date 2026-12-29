# Vitamin B Tablet Emission Survey — Usefulness Gate

November 6, 2026 | One B6 / folic acid / B12 tablet, three emission windows

> **Holder note:** The current holder is the [Biokinetics cell holder](../reference/biokinetics-cell-holder.md); the DIY baselines cited here were taken on the retired Al block ([../issues/known-issues-and-limitations.md](../issues/known-issues-and-limitations.md) §5) and are not directly comparable. This procedure is a **go/no-go optical usefulness check**. It is not the riboflavin (vitamin B2) fingerprint in [fluorescence-home-lab.md](fluorescence-home-lab.md) Experiment 3.

> **Scope:** See which bands from one crushed tablet rise above a matched distilled-water blank. Pyridoxine (B6) is the expected bright band. Folic acid is weaker. Cyanocobalamin (B12) has a steady-state fluorescence quantum yield around `10^-6`; a flat visible window is a valid result, not a failed run. Bands are candidate assignments until a pure-compound control exists.

---

## 1. Goal

Acquire blank-subtracted emission from an aqueous extract of one dietary-supplement tablet (B6, folic acid, 1000 µg B12, red dye, lactose, natural flavor, acacia) in a quartz cuvette. Annotate the pyridoxine, folate, water-Raman, and visible-window guides. After a sanity scan, collect a short series only for windows that show an unclipped band.

---

## 2. Method (locked)

Each window has its own distilled-water blank. Settings must match the sample scan that uses that blank. Do not reuse a tonic-water or water-Raman blank.

| Window | Excitation | Emission | Slits | Speed | Step | Primary guide | Also annotate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `b6` | `290 nm` | `340–480 nm` | `5 nm` | `120 nm/min` | `2 nm` | `370 nm` pyridoxine | — |
| `folate` | `360 nm` | `390–560 nm` | `5 nm` | `120 nm/min` | `2 nm` | `450 nm` folic acid | `410 nm` water Raman |
| `visible` | `530 nm` | `560–650 nm` | `10 nm` | `60 nm/min` | `2 nm` | `600 nm` B12 / red dye | in-window maximum |

Excitation for B6 is `290 nm`, not the literature pyridoxine maximum near `325 nm`. At Ex `325 nm` the water O–H Raman band falls near `365 nm` and sits on the `370 nm` emission. At Ex `290 nm` that Raman band is near `322 nm`, outside the B6 window.

The folate window cannot separate a weak B12 band reported near `433 nm` in DMSO from folic acid. Do not assign a shoulder near `430 nm` to B12. The visible window is the B12 attempt: α-band emission, if any, is near `580–650 nm`, at the edge of the standard PMT. A red dye can occupy the same window.

If a load clips (`999999` / `$PT 0107` / max \|I\| ≥ `900000`): dilute ~`3–5×` and restart that window. If the B6 band is barely visible: concentrate once, then proceed.

---

## 3. Sample prep

Copy the labeled B6 amount, folic-acid amount, and dye name into the run notes. Those amounts decide which band should dominate.

1. Crush one tablet and extract it in `100 mL` distilled water. Do not heat. If the decanted liquid is strongly red, start at `1 tablet / 500 mL` so the dye and B12 visible absorption do not inner-filter the emission.
2. Let binders settle, then decant or filter. If the extract is filtered, filter the water blank the same way.
3. Mark one clear face of the 4-window UV quartz cuvette. Fill with ≥ `~2 mL`. Keep the extract out of strong light; folate and B6 photodegrade.
4. This run has no pure B6, folate, B12, or dye control. A visible-window peak stays "B12 or dye" until a later control.

---

## 4. Distilled-water blank before each window

Run the blank immediately before that window's sample scans, water in the same cuvette and the same marked orientation. The blank removes cuvette scatter, the solvent floor, and — in the folate window — the water Raman band near `410 nm`.

Close the excitation shutter (`$ES 1`) and confirm readback before opening the compartment. Seat the water-filled cuvette, door closed:

```bash
# B6 blank
uv run python scripts/run_freepath_serial.py \
  --port /dev/serial/by-id/<adapter> \
  --stage2-pass --compartment-closed --baud 9600 \
  --ex 290 --em-lo 340 --em-hi 480 --slit 5 --speed 120 \
  --log-dir logs/freepath

# Folate blank
uv run python scripts/run_freepath_serial.py \
  --port /dev/serial/by-id/<adapter> \
  --stage2-pass --compartment-closed --baud 9600 \
  --ex 360 --em-lo 390 --em-hi 560 --slit 5 --speed 120 \
  --log-dir logs/freepath

# Visible blank
uv run python scripts/run_freepath_serial.py \
  --port /dev/serial/by-id/<adapter> \
  --stage2-pass --compartment-closed --baud 9600 \
  --ex 530 --em-lo 560 --em-hi 650 --slit 10 --speed 60 \
  --log-dir logs/freepath
```

Pass that window's `freepath-*.csv` as `--blank`. A blank taken at a different excitation, slit width, speed, or emission span does not match.

---

## 5. Cuvette seating

1. Close the excitation shutter (`$ES 1`) and confirm readback before opening the compartment.
2. Empty the water, rinse if needed, and fill with the tablet extract (≥ `~2 mL`). Wipe exterior faces; remove bubbles.
3. Seat with the marked face on the excitation axis. Close the door fully.
4. After each scan, verify source OFF / `$ES 1` before opening the door. Between reseats, lift and reseat in the same orientation.

---

## 6. Sanity criteria (before a series on that window)

One `--replicate-kind sanity` run per window, sharing one `--series-id`:

- Acquisition `passed` with no overload / `999999` clipping (`clipped: false`)
- For `b6` and `folate`: a local max within **15 nm** of the primary guide, clearly above the blank
- For `visible`: record the guide annotation and the in-window maximum. A flat spectrum completes the survey; it does not earn a replicate series

On failure of `b6` or `folate`, stop that window and diagnose (dilution, seat, fill height, bubbles, blank match, color/inner filter) before collecting replicates.

---

## 7. Usefulness series

Share one `--series-id` across every window. Order is B6, then folate, then visible. Each window starts with its own water blank, then the sanity scan.

A window earns the short series only when sanity is unclipped and shows a local max within `15 nm` of its primary guide, clearly above the blank:

1. **Technical ×3** — cuvette undisturbed; `--replicate-kind technical`
2. **Reseat ×3** — between runs: source OFF → open door → lift and reseat (same orientation) → close → `--replicate-kind reseat`

The visible window may stop after sanity.

Then:

```bash
uv run python scripts/summarize_vitamin_b.py --series-id <stamp>
```

---

## 8. CLI usage

```bash
PORT=/dev/serial/by-id/<adapter>
SERIES=$(date +%Y%m%d-%H%M%S)
EXTRACT="1 tab/100 mL"

# Sanity — B6 (repeat the shape for folate and visible)
uv run python scripts/run_vitamin_b_serial.py \
  --port "$PORT" --stage2-pass --sample-loaded --baud 9600 \
  --window b6 --blank logs/freepath/freepath-<b6-stamp>.csv \
  --extract "$EXTRACT" \
  --replicate-kind sanity --series-id "$SERIES"

# Folate sanity (own blank)
uv run python scripts/run_vitamin_b_serial.py \
  --port "$PORT" --stage2-pass --sample-loaded --baud 9600 \
  --window folate --blank logs/freepath/freepath-<folate-stamp>.csv \
  --extract "$EXTRACT" \
  --replicate-kind sanity --series-id "$SERIES"

# Visible sanity (own blank). A flat result is expected for B12.
uv run python scripts/run_vitamin_b_serial.py \
  --port "$PORT" --stage2-pass --sample-loaded --baud 9600 \
  --window visible --blank logs/freepath/freepath-<visible-stamp>.csv \
  --extract "$EXTRACT" \
  --replicate-kind sanity --series-id "$SERIES"

# Technical replicate (only after that window's sanity passes)
uv run python scripts/run_vitamin_b_serial.py \
  --port "$PORT" --stage2-pass --sample-loaded --baud 9600 \
  --window b6 --blank logs/freepath/freepath-<b6-stamp>.csv \
  --extract "$EXTRACT" \
  --replicate-kind technical --series-id "$SERIES"

# Offline dry-run (freepath_happy answers Ex 350 nm, Em from 400 nm)
uv run python scripts/run_vitamin_b_serial.py \
  --fixture-dir tests/fixtures/freepath_happy \
  --stage2-pass --sample-loaded \
  --window b6 --blank /path/to/blank.csv \
  --ex 350 --em-lo 400 --em-hi 550 --guide 410 --half-window 15
```

Outputs land in `logs/vitamin-b/` (gitignored working copy): raw serial log, §7 JSON sidecar (relative artifact paths; window/extract/peaks aliases), CSV (`wavelength_nm,sample_on,blank,corrected`), and annotated PNG. Publish a closed series with `uv run python scripts/publish_series.py --experiment vitamin-b` → `data/published/vitamin-b/<series_id>/`.

---

## 9. Sources

1. Pyridoxine excitation/emission areas near `325/370 nm` and `250/370 nm`, shifted here to Ex `290 nm` to keep water Raman off the peak — Yang et al., *Study on fluorescence spectra of thiamine, riboflavin and pyridoxine*, SPIE 2016.
2. Folic acid aqueous emission near `449–454 nm`; quantum yield `< 0.005` — Baibarac et al., *Optical properties of folic acid in phosphate buffer solutions*, Scientific Reports 2019; Thomas et al., *Fluorescence of pterin, 6-formylpterin, 6-carboxypterin and folic acid*, Photochem. Photobiol. Sci. 2002.
3. Cyanocobalamin fluorescence quantum yield on the order of `10^-6`, with stimulated emission from the α band near `580–650 nm` — Miller et al., *Ultrafast Excited State Dynamics and Fluorescence from Vitamin B12*, J. Phys. Chem. B 2020.
4. DIY fixture context — [../assessment/water-raman-baseline.md](../assessment/water-raman-baseline.md), [tonic-water.md](tonic-water.md).
5. Series `20261106-115225` write-up — [../assessment/vitamin-b-baseline.md](../assessment/vitamin-b-baseline.md); notebook — [../../notebooks/03_vitamin-b_20261106-115225.ipynb](../../notebooks/03_vitamin-b_20261106-115225.ipynb).
