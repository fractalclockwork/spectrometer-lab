# Water Raman — SNR & Reproducibility: New Holder (A/B) vs Baseline

December 3, 2026 | Comparative assessment

> **Scope:** Distilled-water Raman on the **new sample holding solution** (cuvettes A and B) versus the earlier DIY baseline on the unsecured square-bore block. Do **not** claim factory `500:1` / `L2250140` equivalence. Absolute-peak SNR is **not** comparable across methods without reading §3.

Regenerate tables/figures:

```bash
uv run python scripts/plot_water_raman_campaign_compare.py
```

---

## 1. Executive verdict

| Question | Answer |
| --- | --- |
| Did reseat **wavelength** reproducibility improve? | **Yes.** Reseat peak σ fell from **3.74 nm** (baseline) to **1.52 nm** (A) / **1.95 nm** (B). |
| Did **SNR** improve? | **Not as absolute-peak SNR** (~117 → ~1–2): that drop is mostly a **method confound** (freepath + 10 nm vs empty-cuvette blank + 5 nm). **Continuum-contrast SNR** is the fairer metric: technical mean ~**10** (baseline) → ~**7** (A) / ~**6** (B) — about **1.4–1.7× lower**, consistent with narrower slits, not a dead path. |
| Did **reproducibility of contrast** improve on reseat? | **Yes for A; yes-but-less for B.** Reseat contrast-SNR CV: baseline **83%** → A **35%** → B **52%**. |
| Residual Raman contrast ΔI | Still ~**2.0–3.4k** counts on good seats across all three series — the O–H band is still there. |

**Bottom line:** The new holder tightened **where** the peak lands after reseating. Absolute SNR numbers look catastrophic only if you ignore the blank/slit change; continuum-contrast SNR and residual ΔI show a live Raman band with moderately lower contrast at 5 nm and much more stable reseat contrast on cuvette A than on the old block.

---

## 2. Campaign matrix

| Item | Baseline `20261103-1629` | Cuvette A `20261203-155035-cuvA` | Cuvette B `20261203-161208-cuvB` |
| --- | --- | --- | --- |
| Holder | Unsecured Al square-bore (~17 mm) | **New sample holding solution** | Same as A |
| Blank | Freepath (empty compartment) | **Empty seated cuvette A** | **Empty seated cuvette B** |
| Slits / step / speed | 10 nm / 2 nm / 120 nm/min | **5 nm / 1 nm / 120** | Same as A |
| Em window | 380–420 nm | 380–420 nm | 380–420 nm |
| Transport | Local serial | `pi@cede-pi.local` bridge → `/tmp/ls55-bridge` | Same as A |
| n (sanity / tech / reseat) | 1 / 5 / 5 | 1 / 5 / 5 | 1 / 5 / 5 |
| Published | [`…/20261103-1629`](../../data/published/water-raman/20261103-1629/) | [`…/20261203-155035-cuvA`](../../data/published/water-raman/20261203-155035-cuvA/) | [`…/20261203-161208-cuvB`](../../data/published/water-raman/20261203-161208-cuvB/) |

Earlier **tap-water** SDL run (`20261113-214920`) is a chemistry reject (continuum, peak Δ = −7 nm) — not a fixture baseline and not included in the aggregates below.

Baseline writeup: [water-raman-baseline.md](water-raman-baseline.md).

---

## 3. Method confounders (read before SNR tables)

Two changes moved together between baseline and A/B:

1. **Blank type.** Freepath leaves cuvette/compartment scatter in the “sample” spectrum, so blank-corrected traces sit on a **high continuum floor** (~14–19k counts). Empty-cuvette blanks cancel most of that floor; the corrected absolute peak height collapses to the **thin Raman residual** (~0.3–6k counts). Absolute-peak SNR = `peak / noise` therefore **falls hard** even when residual ΔI is unchanged.
2. **Slits.** 10 nm → 5 nm reduces throughput (roughly area scaling on both Ex and Em). Expect lower contrast SNR even on a perfect seat.

**Metrics used in this report**

| Metric | Definition | Use |
| --- | --- | --- |
| Absolute-peak SNR | Runner: annotated peak intensity / RMS(corrected, 410–420 nm) | Historical; **inflated** on freepath continuum |
| Continuum-contrast SNR | `ls55.review`: residual peak ΔI after linear wings (380–386 & 410–420) / RMS(residual noise outside guide ±8 nm) | **Primary** SNR comparison across methods |
| Residual ΔI | Continuum-subtracted peak height near 397 nm | Physical Raman contrast scale |
| Peak σ (nm) | Sample std of annotated peak wavelength | Wavelength reproducibility |
| Intensity CV (%) | 100 × σ / \|mean\| of annotated peak intensity | Intensity reproducibility (sensitive to blank type) |
| Contrast-SNR CV (%) | 100 × σ / \|mean\| of continuum-contrast SNR | Contrast reproducibility |

---

## 4. SNR change

### 4.1 Absolute-peak SNR (runner) — not apples-to-apples

| Series | Technical | Reseat |
| --- | ---: | ---: |
| Baseline | **117 ± 29** | **129 ± 22** |
| A | **2.3 ± 1.3** | **11.7 ± 5.3** |
| B | **1.1 ± 0.6** | **1.6 ± 2.6** |

The ~50–100× drop in technical absolute SNR is dominated by removing the freepath continuum floor and narrowing slits — **not** evidence that the optical path died.

![Absolute vs continuum-contrast SNR](figures/water-raman-20261203/abs-vs-contrast-snr.png)

Baseline points sit far to the right (high absolute SNR) while contrast SNR stays in a similar vertical band to A/B — absolute SNR was flattering the old method.

### 4.2 Continuum-contrast SNR (fairer)

| Series | Technical contrast SNR | Reseat contrast SNR |
| --- | ---: | ---: |
| Baseline | **10.0 ± 1.7** | **11.8 ± 9.8** |
| A | **6.9 ± 2.8** | **6.3 ± 2.2** |
| B | **5.8 ± 2.7** | **6.1 ± 3.1** |

![Contrast SNR by kind](figures/water-raman-20261203/contrast-snr-by-kind.png)

Technical contrast SNR is ~**1.4×** (A) to ~**1.7×** (B) below baseline — in family with a 5 nm vs 10 nm bandpass change, not a lost Raman band.

### 4.3 Residual Raman ΔI (counts)

Technical mean residual ΔI remains ~**2.5–3.1k** on baseline and both cuvettes (individual runs 2.5–3.4k). The O–H stretch contrast is still present after empty-cuvette subtraction.

![Technical residual overlays](figures/water-raman-20261203/overlay-technical-residuals.png)

---

## 5. Reproducibility change

### 5.1 Peak wavelength

| Series | Technical peak (nm) | Technical σ | Reseat peak (nm) | Reseat σ |
| --- | ---: | ---: | ---: | ---: |
| Baseline | 395.2 | **1.10** | 394.0 | **3.74** |
| A | 398.0 | **0.00** | 397.6 | **1.52** |
| B | 396.6 | **1.34** | 396.6 | **1.95** |

![Reseat peak wavelength](figures/water-raman-20261203/peak-wavelength-reseat.png)

Reseat wavelength scatter is the cleanest seating metric across methods. Both new-holder cuvettes beat the old block; A is tightest.

### 5.2 Intensity CV (annotated absolute peak)

| Series | Technical CV (%) | Reseat CV (%) |
| --- | ---: | ---: |
| Baseline | **0.4** | **64.8** |
| A | **32.4** | **29.0** |
| B | **32.4** | **164.7** |

- Technical intensity CV **worsened** on A/B vs baseline: expected when the absolute peak sits near the noise floor after empty-cuvette blanking (baseline technical intensities were ~19k ± 72 on a tall continuum).
- Reseat intensity CV **improved on A** (29% vs 65%). **B is worse** because reseats 1–2 produced **negative** absolute peak intensities (blank oversubtract); that inflates CV and is not a pure seating metric.

### 5.3 Contrast-SNR CV (reseat)

| Series | Reseat contrast-SNR CV (%) |
| --- | ---: |
| Baseline | **82.7** |
| A | **34.9** |
| B | **51.6** |

Baseline reseat contrast collapsed on two weak seats (contrast SNR ~1.0–1.2 with residual ΔI only ~870–950). A never dropped that low; B stayed above ~2.9.

### 5.4 Per-run tables (A and B)

**Cuvette A**

| Kind | Run | Peak (nm) | Abs I | Abs SNR | Contrast SNR | Residual ΔI |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| sanity | `155414` | 398 | 602 | 1.99 | 8.92 | 2983 |
| technical | `155518` | 398 | 512 | 1.69 | 8.29 | 2845 |
| technical | `155617` | 398 | 927 | 2.18 | 6.56 | 3103 |
| technical | `155717` | 398 | 839 | 2.32 | 7.70 | 2826 |
| technical | `155816` | 398 | 870 | 0.79 | 2.33 | 2528 |
| technical | `155916` | 398 | 1325 | 4.28 | 9.51 | 3089 |
| reseat | `160038` | 398 | 2469 | 6.48 | 7.64 | 2646 |
| reseat | `160206` | 399 | 4722 | 13.99 | 8.72 | 2872 |
| reseat | `160508` | 398 | 5128 | 6.23 | 4.03 | 2974 |
| reseat | `160641` | 398 | 5311 | 18.67 | 7.08 | 2333 |
| reseat | `160857` | 395 | 6148 | 13.20 | 3.91 | 1975 |

**Cuvette B**

| Kind | Run | Peak (nm) | Abs I | Abs SNR | Contrast SNR | Residual ΔI |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| sanity | `161357` | 394 | 253 | 0.57 | 6.75 | 2739 |
| technical | `161457` | 396 | 408 | 0.44 | 2.94 | 2816 |
| technical | `161556` | 396 | 776 | 1.53 | 6.42 | 3381 |
| technical | `161655` | 396 | 713 | 1.97 | 9.21 | 3222 |
| technical | `161755` | 396 | 353 | 0.92 | 7.37 | 2760 |
| technical | `161934` | 399 | 622 | 0.66 | 3.16 | 3080 |
| reseat | `162108` | 400 | **−509** | −1.24 | 6.30 | 2812 |
| reseat | `162226` | 396 | **−755** | −1.04 | 4.26 | 3243 |
| reseat | `162357` | 396 | 1099 | 3.68 | 11.12 | 3387 |
| reseat | `162523` | 396 | 2597 | 2.24 | 2.86 | 3199 |
| reseat | `162850` | 395 | 2214 | 4.31 | 5.79 | 2981 |

B reseats 1–2: absolute annotator latched negative while continuum residual ΔI remained ~2.8–3.2k — another reason absolute SNR misleads.

---

## 6. Cuvette A vs B

| Aspect | A | B |
| --- | --- | --- |
| Technical peak lock | Perfect 398.0 nm (σ 0) | 396.6 ± 1.3 nm |
| Reseat peak σ | **1.52 nm** (best) | 1.95 nm |
| Technical contrast SNR | 6.9 ± 2.8 | 5.8 ± 2.7 |
| Reseat contrast CV | **35%** | 52% |
| Absolute residual health | Always positive | Two negative absolute peaks on early reseats |

A is the stronger demonstration that the new holder improves seating. B still beats baseline on reseat wavelength σ and reseat contrast CV, but sits closer to the blank floor and shows blank-match sensitivity.

---

## 7. Interpretation

1. **Seating hypothesis supported** on wavelength scatter and reseat contrast-SNR stability — especially cuvette A vs the unsecured square-bore baseline.
2. **Do not claim a sensitivity regression from absolute SNR.** Use continuum-contrast SNR and residual ΔI. Those show a live band with a moderate contrast penalty at 5 nm.
3. **Technical intensity CV is not a fair cross-method reproducibility score** after switching to empty-cuvette blanks; prefer peak σ and contrast-SNR CV.
4. **Matched-method redo** (new holder + freepath blank + 10 nm / 2 nm step) would isolate seating from blank/slit confounders if an absolute-SNR comparison to `20261103-1629` is required.
5. Gateway path worked (`kill_xe` control + series acquisition); two intermittent empty-read timeouts were retried and quarantined under `logs/water-raman/_failed/`.

---

## 8. Artifacts and follow-ups

| Artifact | Path |
| --- | --- |
| Plot / stats script | [`scripts/plot_water_raman_campaign_compare.py`](../../scripts/plot_water_raman_campaign_compare.py) |
| Figures | [`figures/water-raman-20261203/`](figures/water-raman-20261203/) |
| Aggregate JSON | [`figures/water-raman-20261203/campaign-compare-summary.json`](figures/water-raman-20261203/campaign-compare-summary.json) |
| Experiment procedure §10 | [../experiments/water-raman.md](../experiments/water-raman.md) |

- [ ] Label physical cuvettes A/B (material, path, markings) in sidecars / catalog.
- [ ] Matched-method redo on new holder (freepath + 10 nm) for intensity-comparable absolute SNR vs baseline.
- [ ] Investigate B empty-cuvette oversubtract on early reseats (orientation, fill, stray scatter).
- [x] Harden IOP link retries / busy wait; demote byte bridge to debug — see [../software/control-plane.md](../software/control-plane.md).
