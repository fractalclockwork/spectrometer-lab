# SFSU Spectroscopy Engineering Lab — LS 55 progress + roadmap

Open [sfsu-ls55-progress-roadmap.html](sfsu-ls55-progress-roadmap.html) in a browser. Arrow keys or space advance. Press `n` for the notes under the current slide, `f` for fullscreen. Print to PDF with backgrounds on (landscape letter).

The beats below sum to **~5:00**. This talk assumes the room already knows the intro: what the LS 55 is, that we drive it over RS-232, and that aqueous baselines (water Raman, tonic, vitamin tablet) already exist. Lead with what changed and what comes next.

Claims stay inside the bench record. Do not claim factory `500:1` or brochure ±1 nm while Gate D seating is open. The EEM contour is a diagnostic, not a fingerprint.

The paragraphs below are the same words as the notes in the deck.

---

## 1. Title — 0:15 (through 0:15)

Progress and roadmap for the LS 55 since the intro talk. Same instrument: firmware F1, serial 79787, our Python host. Today is what tightened, what we learned from the first EEM, and the software stages ahead.

## 2. Where we stand — 0:40 (through 0:55)

Hardware bring-up Stages 1 through 3 passed on 28 October. Stage 0 — robust boot, USB by-id discovery, and Xe kill after link loss — passed on 3 November. The Stage 1 operator console is in the tree: Setup, Acquire, Results. It is awaiting operator sign-off. Gate D, the sample seat, is still open. The aqueous baselines from the intro — water Raman, tonic, vitamin tablet — still stand.

## 3. New holder: wavelength win — 0:55 (through 1:50)

We swapped to a new sample holding solution and compared cuvettes A and B against the unsecured square-bore baseline. Reseat peak-wavelength sigma fell from 3.74 nanometers on the old block to 1.52 on cuvette A, and 1.95 on B. Where the peak lands after a lift is much tighter. Intensity and contrast still move when you reseat — Gate D fastening is still the unlock for brochure claims.

## 4. Raman still live — 0:50 (through 2:40)

Absolute-peak SNR looks catastrophic if you ignore the method change: empty-cuvette blank and 5 nanometer slits versus freepath and 10. Continuum-contrast SNR is the fairer number: about 10 on the baseline, about 7 on A, about 6 on B. Residual Raman contrast is still two to three thousand counts on good seats. Prefer cuvette A. The band is live; the seat still limits intensity.

## 5. First EEM — 0:55 (through 3:35)

We ran the first nested-emission excitation–emission matrix: distilled water, cuvette B, calibrated-minimum 2.5 nanometer slits. The pipeline works — blank matrix, sample matrix, rebuild, contour. As a fingerprint plot it fails: scatter and blank residuals dominate the heatmap; the O–H ridge does not stand out visually. In the numbers, Stokes tracking is weak but real on Ex 330 to 355. Narrow slits did not help a broad Raman feature. Redo on A at 5 or 10 nanometers, Ex 330 to 350 only.

## 6. Roadmap — 0:55 (through 4:30)

Stage 1 next: sign off the operator console. Stage 2 is quantitation, validation, TimeDrive. Stage 3 is sync scan, proper EEMs, emission correction, Autopol. Stage 4 and beyond treat the LS 55 as a spectrometer core with open-hardware plugins — fold-mirror transmission is on order, then UV fiber and motion. Gate D fastening remains the hardware unlock before brochure sensitivity claims.

## 7. Ask / next — 0:30 (through 5:00)

Three near-term asks: sign off Stage 1, fasten the seat, and redo the water-Raman EEM on cuvette A at 5 or 10 nanometers. Happy to open the console afterward at localhost 8055.
