# Excitation–Emission Matrix (EEM) — Theory & Water-Raman Plan

December 4, 2026 | First acquire campaign: cuvette **B** @ `2.5 nm` slits (empty seated blank → fill)

> **Scope:** Theory of excitation–emission matrices and locked acquisition plans for mapping the water O–H Raman ridge across a short Ex grid. Continues the A/B new-holder method ([water-raman.md](water-raman.md) §10; [../assessment/water-raman-new-holder-20261203.md](../assessment/water-raman-new-holder-20261203.md)). Do **not** claim factory `500:1` / `L2250140` equivalence. Runner: nested Em scans via `scripts/run_eem_serial.py`.

---

## 1. Theory

### 1.1 What is an EEM?

An **excitation–emission matrix (EEM)** is intensity as a function of both excitation and emission wavelength — a 3D surface usually shown as a contour plot or heatmap of $I(\lambda_\mathrm{ex}, \lambda_\mathrm{em})$ ([HORIBA: What is an Excitation Emission Matrix?](https://www.horiba.com/int/scientific/technologies/fluorescence-spectroscopy/what-is-an-excitation-emission-matrix-eem/)).

EEMs are widely used where multi-component fluorescence identification is needed. In water quality work they fingerprint chromophoric dissolved organic matter (CDOM) — amino acids, humic/fulvic acids, and related decay products — often at ppb levels. Multivariate methods (PCA, CLS, PARAFAC) extract components from the full matrix; those analyses are **later**, not this campaign.

### 1.2 Limits of scanning fluorometers (context)

HORIBA notes three practical limits of traditional scanning EEMs:

1. **Inner-filter effect (IFE)** — at absorbance $\gtrsim 0.1$–$0.2$, excitation is attenuated along the path (primary IFE) and emission is reabsorbed (secondary IFE), distorting the measured spectrum. True concentration-independent fingerprints need absorbance-aware correction (e.g. A-TEEM on instruments that measure $A$ and fluorescence together).
2. **No simultaneous absorbance** — a pure fluorometer misses non-fluorescent absorbers that matter for multi-component ID.
3. **Speed** — single-channel stacks take many minutes to an hour; samples must be stable over the full acquisition.

On this LS 55, **A-TEEM is out of scope**. Distilled water in a 10 mm path at these wavelengths sits well below IFE concern — IFE/A-TEEM stay as theory context only. The practical constraint that shapes this plan is **speed**: we use a **ridge-focused** Ex/Em window, not a full UV–Vis CDOM grid (hours + Rayleigh overload risk).

### 1.3 Scatter geometry (this lab’s signal)

In the Ex–Em plane, elastic and inelastic scatter appear as **diagonal ridges**, not broad fluorescence blobs:

| Feature | Locus | Role in this campaign |
| --- | --- | --- |
| **Rayleigh** | $\lambda_\mathrm{em} = \lambda_\mathrm{ex}$ (2nd order near $2\lambda_\mathrm{ex}$) | Stray/scatter diagonal; often clips the detector |
| **Water O–H Raman** | Constant Stokes shift $\Delta\tilde{\nu} \approx 3400\,\mathrm{cm}^{-1}$ | **Measurand** — the ridge we map |

Stokes emission wavelength for a fixed Raman shift:

$$
\lambda_\mathrm{em}(\lambda_\mathrm{ex})
  = \left(\frac{1}{\lambda_\mathrm{ex}} - \frac{3400}{10^{7}}\right)^{-1}
$$

(with $\lambda$ in nm). At Ex `350 nm` → Em ≈ `397 nm` — the locked water-Raman guide in [water-raman.md](water-raman.md).

In fluorophore EEMs the Raman ridge is usually a **scatter artifact to mask** (Stage 3 roadmap: Rayleigh/Raman mask). Here the ridge **is** the signal; the same mask later protects mixture EEMs (Expts 3/5).

```mermaid
flowchart LR
  subgraph plane ["Ex–Em plane"]
    direction TB
    R["Rayleigh: Em = Ex"]
    W["Water Raman: Δν ≈ 3400 cm⁻¹"]
    P["Guide point (350, 397)"]
  end
  R -.->|"parallel Stokes offset"| W
  W --> P
```

---

## 2. Campaign goal

Map the water O–H Raman ridge across a short Ex range on the **new sample holder**, blank-corrected with an **empty seated cuvette**, for:

1. **Cuvette A first** — strongest reseat demo from the A/B assessment.
2. **Cuvette B** — paired A/B compare on the same grid.

**Success criteria (geometry + contrast):**

- Blank-corrected heatmap shows a ridge along the Stokes locus (not a vertical Em-only blob at one Ex).
- Ex=`350` Em slice: local max near `397 nm`; continuum residual ΔI in the same family as A/B technicals (~`2`–`3k` counts).
- Optional: A vs B difference map; ridge peak Em vs Ex vs formula.

**Non-goals:** factory `500:1`, CDOM fingerprinting, A-TEEM, PARAFAC/PCA, absolute-peak SNR as a cross-method score (see A/B assessment §3).

---

## 3. Method (locked)

Continues A/B method deltas: empty seated-cuvette blank, `5 nm` slits, `1 nm` Em step.

| Parameter | Value |
| --- | ---: |
| Sample | Distilled water, 4-window UV quartz |
| Holder | New sample holding solution |
| Blank | Empty **seated** cuvette (same A or B), **full EEM grid** |
| Slits (`$SX` / `$SM`) | `5.0 nm` |
| Scan speed (`$SS`) | `120 nm/min` |
| Em step (`$SI`) | `1.0 nm` |
| Ex grid | `330–370 nm`, step `5 nm` (9 lines; centers on `350`) |
| Em window (`$AL` / `$AH`) | `360–440 nm` |
| Acquire mode | Nested Em scans (`mx=1`); one Em sweep per Ex |
| Guide (Ex `350` slice) | `397 nm` |
| Reach | Prefer Pi HTTP IOP ([../software/pi-iop.md](../software/pi-iop.md)); lease + byte bridge only as break-glass |

**Why this Em window:** Covers the Raman locus for Ex `330–370` (Em ≈ `373`–`423 nm`). Starts above Ex=`350` Rayleigh (`350 nm`) to reduce clip risk at the known working Ex; Rayleigh enters the window for Ex ≳ `360 nm`.

**Predicted Raman Em (nm) on the Ex grid** ($\Delta\tilde{\nu} = 3400\,\mathrm{cm}^{-1}$):

| Ex | Em (Stokes) |
| ---: | ---: |
| 330 | ~373 |
| 335 | ~379 |
| 340 | ~385 |
| 345 | ~391 |
| 350 | ~397 |
| 355 | ~404 |
| 360 | ~410 |
| 365 | ~417 |
| 370 | ~423 |

**Time budget:** ~9 Em scans × `(80 nm) / (120 nm/min)` ≈ **6–10 min** per matrix; blank + sample ≈ **15–20 min** per cuvette.

### 3.1 Acquisition sequence (per cuvette)

1. Seat empty cuvette A (or B); door closed; shutter policy per water-Raman SOP.
2. Acquire **blank EEM**: Em `360–440` at each Ex in `330, 335, …, 370`.
3. Fill with distilled water (≥ ~`2 mL`); wipe faces; reseat same orientation; door closed.
4. Acquire **sample EEM** on the same grid.
5. Blank-subtract pointwise per Ex line; stack into $I(\mathrm{Ex}, \mathrm{Em})$.

Prefer HTTP IOP on the Pi ([../software/control-plane.md](../software/control-plane.md)). Use `scripts/run_eem_serial.py` (see §5).

### 3.2 Sanity gate

Before treating a matrix as closed:

- No overload / `999999` clipping on the Raman ridge (Rayleigh at higher Ex may still spike — flag, do not require zero clips on the diagonal).
- Ex=`350` blank-corrected slice: local max with **|Δ| ≤ 5 nm** of `397 nm`.
- Continuum residual ΔI on that slice in the ~`2`–`3k` family at `5 nm` slits (absolute-peak SNR secondary). At `2.5 nm` (§5) expect lower ΔI — ridge geometry is the gate, not A/B contrast match.

### 3.3 Plot plan (when data exists)

- Heatmap / contour of blank-corrected $I(\mathrm{Ex}, \mathrm{Em})$ via `scripts/plot_eem_contour.py`.
- Overlay Rayleigh $\lambda_\mathrm{em} = \lambda_\mathrm{ex}$ (where in-window) and Raman locus for `3400 cm⁻¹`.
- Extract ridge peak Em vs Ex; compare to the Stokes table above.
- Optional A vs B difference map.
- Assessment writeup later under `docs/assessment/` (not part of this SOP pass).

---

## 4. Software / Stage 3

| Horizon | Work |
| --- | --- |
| **Near-term** | `scripts/run_eem_serial.py` (nested Em / blank+sample) + `scripts/plot_eem_contour.py` |
| **Stage 3** | Rayleigh/Raman **mask** for fluorophore EEMs; sync scan (`$MX`/`$MQ`) — see [../software/features-and-roadmap.md](../software/features-and-roadmap.md). |

`ls55/acquire.py` today: `mx=1` (Em) and `mx=2` (Ex). Synchronous `mx=3` is deferred. The EEM runner loops `run_freepath` Em lines at stepped Ex.

---

## 5. Campaign B @ 2.5 nm (first acquire)

Highest **calibrated** resolution on cuvette **B**. Empty seated B starts the blank; then fill → scout → sample matrix.

| Parameter | Value |
| --- | ---: |
| Cuvette | **B** (A deferred) |
| Blank | Empty **seated** B, full Ex grid (do **not** reuse 5 nm A/B blanks) |
| Slits (`$SX` / `$SM`) | **`2.5 nm`** (calibrated Ex floor; match Em — do not use `$SM 0`) |
| Scan speed (`$SS`) | **`60 nm/min`** (~2× flash averaging vs A/B `120`) |
| Em step (`$SI`) | `1.0 nm` |
| Ex grid | `330–370 nm`, step `5 nm` (9 lines) |
| Em window | `360–440 nm` |

**Expect** residual ΔI well below the ~`2`–`3k` (5 nm) A/B family. Sanity = ridge visible along the Stokes locus, not contrast parity with §3.

**Time:** blank + sample ≈ **25–35 min** plus fill/reseat.

### 5.1 Sequence (blank-first)

1. Confirm Pi IOP / serial reach; shutter OFF before any door open ([../software/pi-iop.md](../software/pi-iop.md)).
2. **Blank EEM** — empty B seated, door closed (`--phase blank`).
3. Fill ≥ ~`2 mL` distilled water; wipe; reseat same orientation; door closed.
4. **Scout** — single Em at Ex `350` (`--phase sample --ex-list 350`). PASS if local max within ±`5 nm` of `397 nm` and finite contrast. On FAIL, stop.
5. **Sample EEM** — full Ex grid (`--phase sample`, same `--series-id`).
6. Contour plot; publish under `data/published/eem/` when closed.

### 5.2 CLI

```bash
PORT=/dev/serial/by-id/<adapter>   # or Pi IOP / debug bridge path
SERIES=$(date +%Y%m%d-%H%M%S)-cuvB-2p5nm

# 1) Blank EEM — empty seated B
uv run python scripts/run_eem_serial.py \
  --port "$PORT" --stage2-pass --compartment-closed \
  --phase blank --cuvette B --series-id "$SERIES"

# 2) Fill cuvette B with distilled water, reseat, door closed — then scout:
uv run python scripts/run_eem_serial.py \
  --port "$PORT" --stage2-pass --sample-loaded \
  --phase sample --cuvette B --series-id "$SERIES" \
  --ex-list 350

# 3) Full sample EEM (after scout PASS):
uv run python scripts/run_eem_serial.py \
  --port "$PORT" --stage2-pass --sample-loaded \
  --phase sample --cuvette B --series-id "$SERIES"

# 4) Contour
uv run python scripts/plot_eem_contour.py \
  --matrix "logs/eem/${SERIES}/matrix.csv" \
  --out "logs/eem/${SERIES}/eem-contour.png" \
  --title "Cuvette B water Raman EEM @ 2.5 nm"
```

Outputs: `logs/eem/<series-id>/blank/blank-ex*.csv`, `…/sample/sample-ex*.csv`, `…/matrix.csv`, sidecars `eem-blank-*.json` / `eem-sample-*.json`.

If a sample run is interrupted mid-grid, resume with `--ex-list` for the missing Ex values, then rebuild the full matrix offline:

```bash
uv run python scripts/run_eem_serial.py --rebuild-matrix --series-id "$SERIES"
```

### 5.3 Results (series `20261204-182514-cuvB-2p5nm`)

Blank EEM PASS (Rayleigh `999999` warnings at Ex `360`/`365`/`370`). Scout Ex `350`: local max near `398 nm`. Full sample matrix: 9×81 points after resume + `--rebuild-matrix`. Contour: [`../assessment/figures/eem-cuvB-2p5nm/eem-contour.png`](../assessment/figures/eem-cuvB-2p5nm/eem-contour.png). Working copy: `logs/eem/20261204-182514-cuvB-2p5nm/`.

**Assessment (verdict, scatter avenues, metrology + accessible-sample roadmap):** [../assessment/eem-cuvB-2p5nm-20261204.md](../assessment/eem-cuvB-2p5nm-20261204.md).

Offline dry-run (fixture Em range must cover `--em-lo`/`--em-hi`):

```bash
uv run python scripts/run_eem_serial.py \
  --fixture-dir tests/fixtures/freepath_happy \
  --stage2-pass --compartment-closed \
  --phase blank --cuvette B --series-id offline-smoke \
  --ex-list 350 --em-lo 400 --em-hi 550 --slit 2.5
```

---

## 6. Sources

1. [HORIBA — What is an Excitation Emission Matrix (EEM)?](https://www.horiba.com/int/scientific/technologies/fluorescence-spectroscopy/what-is-an-excitation-emission-matrix-eem/)
2. Water-Raman SOP and A/B campaign: [water-raman.md](water-raman.md), [../assessment/water-raman-new-holder-20261203.md](../assessment/water-raman-new-holder-20261203.md).
3. Stage 3 Synchronous + EEM: [../software/features-and-roadmap.md](../software/features-and-roadmap.md).
4. Stokes / guide heritage: O–H ~`3400 cm⁻¹` → ~`397 nm` at Ex `350 nm` — [../reference/spectral-reference-charts.md](../reference/spectral-reference-charts.md).
5. Campaign assessment + roadmap: [../assessment/eem-cuvB-2p5nm-20261204.md](../assessment/eem-cuvB-2p5nm-20261204.md).
