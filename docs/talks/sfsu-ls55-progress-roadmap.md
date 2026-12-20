# SFSU Spectroscopy Engineering Lab — LS 55 progress + roadmap

Open [sfsu-ls55-progress-roadmap.html](sfsu-ls55-progress-roadmap.html) in a browser. Arrow keys or space advance. Press `n` for notes, `f` for fullscreen. Print to PDF with backgrounds on (landscape).

The beats below sum to **~5:00**. Assumes the room already knows the intro. Lead with what tightened, the fair-SNR lesson, the first EEM, and staged architecture — including fold-mirrors now in hand.

Claims stay inside the bench record. Do not claim factory `500:1` or brochure ±1 nm while Gate D is open. The EEM is a diagnostic, not a fingerprint.

The paragraphs below are the same words as the notes in the deck.

---

## 1. Title — 0:12 (through 0:12)

Progress and roadmap for the LS 55. Same instrument: firmware F1, serial 79787, our Python host. Holder repeatability, fair Raman SNR, first EEM diagnostics, and the staged architecture ahead.

## 2. Key outcomes — 0:25 (through 0:37)

Four headlines. Hardware and Stage 0 passed. Cuvette A reseat sigma is 1.52 nanometers, down from 3.74. Continuum-contrast SNR is about 7 — the Raman band stays live. Gate D, the sample seat, still blocks brochure claims.

## 3. Program status — 0:25 (through 1:02)

Verified: bring-up through October 28, Stage 0 on November 3, Xe kill after link loss, and the aqueous baselines. Open: Stage 1 console sign-off, Gate D mount, and brochure specs. Console is at localhost 8055.

## 4. Section — new holder — 0:08 (through 1:10)

Bench study, 3 December. New sample holder repeatability: cuvettes A and B against the unsecured baseline at excitation 350.

## 5. Big number — 0:20 (through 1:30)

Cuvette A cuts wavelength scatter 59 percent: 3.74 down to 1.52 nanometers. B lands at 1.95. Intensity still shifts on lift — Gate D fastening remains required.

## 6. Plot — 0:25 (through 1:55)

The reseat peak-wavelength plot. Baseline is scattered. A clusters tightest near the 397 nanometer guide. Prefer A.

## 7. Fair SNR methodology — 0:25 (through 2:20)

Why absolute-peak SNR misleads. Baseline used a freepath blank and 10 nanometer slits. A and B used empty-cuvette blanks and 5 nanometer slits. Continuum collapse is not a dead optical path. Quote continuum-contrast SNR instead. These are the 10 millimeter four-window quartz cells.

## 8. Terminology — 0:20 (through 2:40)

Three terms. Floor drop: narrow slits lower background. Continuum collapse: empty-cuvette blank pulls the baseline down. Dead optical path: blocked optics yield zero Raman. A lower blank-subtracted baseline lowers absolute peak height without killing the band.

## 9. SNR comparison — 0:25 (through 3:05)

Raman band is live across all seats. Baseline about 10 technical and 12 reseat. A about 7 and 6.3. B about 6 and 6.1. Residual contrast still two to three thousand counts. Prefer A; the seat still limits intensity.

## 10. First EEM — 0:25 (through 3:30)

Pipeline yes, fingerprint no. Cuvette B at 2.5 nanometer slits, Ex 330 to 370, Em 360 to 440. End-to-end blank, sample, rebuild, contour works. Scatter dominates the heatmap. Narrow slits starve a broad Raman feature. Weak numerical Stokes tracking on Ex 330 to 355.

## 11. Next EEM protocol — 0:15 (through 3:45)

Corrected protocol: cuvette A, 5 to 10 nanometer slits, excitation 330 to 350 only — avoid the high-scatter red tail.

## 12. Roadmap — 0:25 (through 4:10)

Staged platform. Stage 0 pass. Stage 1 awaiting sign-off. Stage 2 after Gate D. Stage 3 has the first EEM diagnostic. Stage 4 plus: mirrors arrived, building mounts. The LS 55 is the spectrometer core; plugins hang off the service.

## 13. Fold-mirror mount — 0:25 (through 4:35)

Kinematic fold-mirror mount. Center bolt compresses a rubber grommet for a compliant pivot. Three set screws tune tip and tilt. Mirrors are in hand for Stage 4 plus transmission. Next: fabricate holders for each folding mirror.

## 14. Four asks — 0:18 (through 4:53)

Sign off Stage 1. Fasten Gate D. Redo the water-Raman EEM on A at 5 to 10 nanometers. Build the three-screw kinematic holders. Console walkthrough available at localhost 8055.

## 15. Image sources — 0:07 (through 5:00)

Cuvette product photo from StonyLab. Bench plots from our assessment figures.
