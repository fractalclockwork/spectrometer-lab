# Wavelength and Wavenumber Reference Charts

November 13, 2026 | How to read the LS 55 capability and intensity figures

Two charts put the published operating windows of this bench LS 55 (firmware **F1**, SN **79787**) on the same axes as the DIY baselines recorded so far. They are a map of where the instrument is specified to work and where light has actually been recorded. They are not a lamp-calibration curve and not a factory acceptance test.

| Chart | File | Horizontal axis |
| --- | --- | --- |
| Wavelength | [figures/wavelength-reference.png](figures/wavelength-reference.png) | Linear in wavelength (nm). Wavenumber (cm⁻¹) is the top scale, so its ticks are uneven. |
| Wavenumber | [figures/wavenumber-reference.png](figures/wavenumber-reference.png) | Linear in wavenumber. Wavelength is the top scale. Ultraviolet is on the left in both charts, so the bands line up when the two figures are compared. |

Regenerate both after a new published series:

```bash
uv run python scripts/plot_spectral_reference.py
```

Bounds and series choices live in [`scripts/plot_spectral_reference.py`](../../scripts/plot_spectral_reference.py). Numeric specifications: [instrument-specs.md](instrument-specs.md). DIY scorecard: [../assessment/measured-vs-specs.md](../assessment/measured-vs-specs.md).

---

## 1. Which chart to use

Use the **wavelength** chart to plan a scan. Monochromator commands (`$GM`), slit bandpass, and the emission windows in the experiment notes are all in nanometres, and equal distances on that chart are equal wavelength steps.

Use the **wavenumber** chart when the question is about energy. Raman shifts and the gap between an excitation and its emission are differences of wavenumber:

\[
\tilde\nu\ (\mathrm{cm}^{-1}) = \frac{10^{7}}{\lambda\ (\mathrm{nm})}
\]

A Stokes shift is excitation wavenumber minus emission wavenumber. The water O–H guide used here (excitation `350 nm`, emission `397 nm`) is \(10^{7}/350 - 10^{7}/397 = 3383\ \mathrm{cm}^{-1}\).

The same spectrum looks different on the two charts, and that difference is the point. From `200` to `400 nm` is one octave of energy (`50 000` to `25 000 cm⁻¹`). From `400` to `800 nm` is the next octave, squeezed into the right-hand side of the wavenumber chart. Ultraviolet therefore dominates the wavenumber figure, and the visible band looks narrow. Nothing about the instrument changed between the two files.

The axis stops at `1050 nm` (`9524 cm⁻¹`). Mid-infrared is far off the right edge. Both monochromators can also be set to zero order; that setting is not a wavelength and does not appear as a mark.

---

## 2. The color bands

| Band on the chart | Wavelength | Rough wavenumber |
| --- | --- | --- |
| Ultraviolet | below `400 nm` | above `25 000 cm⁻¹` |
| Visible | `400–700 nm` | `25 000–14 286 cm⁻¹` |
| Infrared (near-IR on this scale) | above `700 nm` | below `14 286 cm⁻¹` |

The visible band is tinted violet → blue → green → yellow → orange → red as a reading aid. Those stripes are not a calibrated color-matching function. The cuts at `400` and `700 nm` are the chemistry-lab split that keeps the three regions from overlapping. CIE photopic vision is the wider interval `380–780 nm`; a feature at `380 nm` is ultraviolet on these charts and still visible to the eye.

---

## 3. Top panel — what the instrument can address

Each horizontal bar is a published range. A planned setting has to land on the bar that owns it.

| Row | Meaning | Use it for |
| --- | --- | --- |
| Excitation monochromator | `200–800 nm` | Choosing the excitation wavelength (`$GM` Ex). |
| Rhodamine `$CX` | `230–630 nm` | The span where the built-in rhodamine quantum counter absorbs and the excitation correction is specified. It fluoresces near `650 nm`. |
| Emission, standard S5 | `200–650 nm` | Emission scans on the standard photomultiplier. The guide says this response falls to zero past `650 nm`. |
| Emission, optional R928 | `200–900 nm`, hatched | Firmware accepts `900.0 nm`. The red-sensitive tube is optional. This unit's tube is not readable over RS-232 and has not been confirmed visually. |
| Emission cut-on filters | ticks at `290`, `350`, `390`, `430`, `515 nm` | Manual high-pass wheel. The **×** is firmware `$FW` position 5, which is `530 nm` where the manual lists `515 nm`. |
| Measured rows | one bar per published emission window | Wavelengths already scanned. The black triangle on each bar is that series' excitation. |

Read a measured row as a span, not as a spectrum. "Water Raman Em `380–420 nm`" means the scan covered that interval. The shape of the band is in the middle panel.

The hatched R928 bar extending past the orange S5 bar is the open question on this bench: commands to `900 nm` will be accepted, and the standard detector is specified to be dark there until the tube is identified.

---

## 4. Middle panel — shape, each curve scaled to its own peak

The vertical axis is blank-subtracted counts divided by that curve's own maximum. Every measured trace therefore touches `1`. A tall curve and a short curve are drawn the same height on purpose. This panel answers "where is the band," not "how bright was the sample."

The curve is the pointwise **median** of the unclipped runs of one kind:

| Trace | Runs | What the crest is |
| --- | --- | --- |
| Water Raman | 5 technical | Median-spectrum maximum `394.0 nm`. The mean of the five reported peak positions is `395.2 nm`; those are different summaries. Guide `397 nm`. |
| Tonic water | 3 technical | Broad quinine band, median maximum `444.0 nm`. Guide `450 nm`. |
| B6 window | 3 technical | Broad crest at `400.0 nm`. The `370 nm` guide sits on the rising edge. The assessment's `384 nm` tag is the edge of a `370 ± 15 nm` search, not this crest. |
| Folate window | 3 technical | Median maximum `438.0 nm`. Guide `450 nm`. |
| Visible window | 1 sanity scan | The maximum is the first point, `560 nm`. The trace falls from there. There is no crest at the `600 nm` guide. |

Dotted vertical lines mark those guides (`370`, `397`, `450`, `600`). A guide is a literature or procedure wavelength. The dot on each trace at height `1` is the measured maximum of the median curve.

### The brown step is a bound, not a lamp curve

From `200` to `650 nm` the brown line sits at `1`, then drops to `0`. The user's guide does not publish xenon-lamp irradiance at each wavelength, so this line is not "expected photons." It is the standard-photomultiplier specification drawn on the same axis: the instrument is specified to operate inside that window, and the modified S5 response is specified to fall to zero past `650 nm`. Height `1` means "inside the published window."

The dashed purple segment from `650` to `900 nm` is only the extra reach of the optional R928. It is drawn past `650 nm` so it does not hide the S5 step. Treat it as unavailable until the tube in this unit is identified.

Every published scan so far ends at or before `650 nm`, so every measured curve lies inside the standard window. The empty region past `650 nm` is specified-dark for the standard tube, and it is also unmeasured on this bench.

### Negative stretches are subtraction, not inverted peaks

Folate, and the short-wavelength foot of the B6 window, go below zero. Corrected intensity is sample-on minus a matched water blank. The light-red tablet extract absorbs more scatter than the blank, so the difference is negative in the wings. That is a real blank-subtraction result. It is not a fluorescence band.

---

## 5. Lower panel — brightness, relative to the measured Raman peak

Here the curves share one scale. `1.0` is the water-Raman median peak (`18 906` counts at `394 nm`). Other heights are "how many times that peak."

| Series | Maximum on this scale | Counts at that maximum | Optics |
| --- | ---: | ---: | --- |
| Water Raman | `1` | `18 906` | Ex `350 nm`, `10 nm` slits, `120 nm/min` |
| Tonic water | `6.7×` | `127 555` | Ex `350 nm`, `5 nm` slits, `120 nm/min`, ~`1:450` |
| B6 window | `2.0×` | `37 485` | Ex `290 nm`, `5 nm` slits, `120 nm/min` |
| Folate window | `0.17×` | `3 296` | Ex `360 nm`, `5 nm` slits, `120 nm/min` |
| Visible window | `3.7×` at the `560 nm` edge | `70 712` | Ex `530 nm`, `10 nm` slits, `60 nm/min` |

The visible trace is high at its first point and falls through the window. On this scale that looks like a bright band. It is the short-wavelength end of a falling continuum, and the procedure stopped after one sanity scan because no crest appeared near `600 nm`.

Slits, scan speed, excitation, and sample are not held constant down this panel. A higher curve means "more counts on that run," which is the right comparison for "what has this bench seen." It is not a quantum yield, and it is not an excitation spectrum. Emission correction for grating and photomultiplier response is still a host-side feature and was not applied.

### The two ticks in the ultraviolet

Both ticks are drawn only between about `210` and `280 nm`, clear of the measured bands.

- **Blue tick, height `1`.** The measured water-Raman peak. The same height the Raman trace reaches at `394 nm`.
- **Brown tick, height `4.1`.** The brochure water-Raman specification is signal-to-noise `500:1` (excitation `350 nm`, `10 nm` slits, factory cell holder). This fixture's calibration block is `123 ± 25` (`n = 10`, technical plus reseat). If the noise floor stayed at the measured value, a `500:1` peak would sit `500/123 ≈ 4.1` times higher than the peak we recorded. The tick is that factor, placed at the ultraviolet edge so it cannot be mistaken for a point on the tonic or Raman curve.

The brochure states that ratio at one test condition. It does not state an intensity at every wavelength. Comparing the tonic crest (`6.7×`) with the brown tick (`4.1×`) does not say the instrument beat the specification: tonic water is a strong fluorophore, the slits were `5 nm` rather than `10 nm`, and the specification is a signal-to-noise ratio on the factory holder, which this unsecured square-bore block is not.

---

## 6. Reading one feature across the chart

**Water Raman, excitation `350 nm`.** The top panel shows a short emission bar at `380–420 nm` with the triangle at `350 nm`. The middle panel shows a narrow hump whose median maximum is `1.8 nm` short of the `397 nm` guide (`394.0 nm` on the median curve). The lower panel shows that hump defining the scale. In wavenumber the guide is a `3383 cm⁻¹` Stokes shift; the median peak is `3191 cm⁻¹` (`10^{7}/350 − 10^{7}/394`).

**Tonic water, same excitation.** The emission bar is `400–550 nm`. The middle panel is a broad band peaking at `444 nm`, `6 nm` short of `450 nm`. The lower panel is the brightest crest in the set, about `6.7` Raman peaks, unclipped, at roughly one part tonic in `450` parts water.

**B6 window, excitation `290 nm`.** Chosen so the water Raman band (near `322 nm` at this excitation) falls outside `340–480 nm`. The crest at `400 nm` is real on the median; `370 nm` is the literature guide and lies on the shoulder.

**Folate window, excitation `360 nm`.** A weak crest near `438 nm` on a baseline that goes negative. The `410 nm` water-Raman position for this excitation is on the shoulder of the same band, not a separate peak.

**Visible window, excitation `530 nm`.** The bar ends at `650 nm`, the standard-tube limit. The trace starts high and falls. That is the recorded result of the B12 / red-dye attempt: no emission crest near `600 nm`.

---

## 7. What a careful reading stops short of

- Factory wavelength accuracy `±1.0 nm` and reproducibility `±0.5 nm` are still open. The DIY peaks land a few nanometres short of the guides, and reseating the cuvette moves intensity more than wavelength.
- Factory water-Raman sensitivity `500:1` is still open. `123 ± 25` is the DIY-fixture calibration, not an `L2250140` result.
- The brown step is the detector specification. It is not the xenon lamp's relative spectral irradiance, and `$CX` has not been checked with an excitation scan.
- The hatched bar to `900 nm` is a firmware limit plus an optional tube. It is not evidence that this unit detects past `650 nm`.
- Counts are uncorrected for emission-path response. Band shape across a wide window still includes the grating and the photomultiplier.
- The holder was the unsecured aluminum square-bore block, since replaced by the Biokinetics holder. These charts describe that fixture.

---

## Sources

1. [instrument-specs.md](instrument-specs.md) — published windows, rhodamine correction, filter-wheel discrepancy, water-Raman specification.
2. [../assessment/measured-vs-specs.md](../assessment/measured-vs-specs.md) — DIY scorecard against those specifications.
3. [../assessment/water-raman-baseline.md](../assessment/water-raman-baseline.md), [../assessment/tonic-water-baseline.md](../assessment/tonic-water-baseline.md), [../assessment/vitamin-b-baseline.md](../assessment/vitamin-b-baseline.md) — the series drawn here.
4. [`scripts/plot_spectral_reference.py`](../../scripts/plot_spectral_reference.py) — the figure generator.
