# ls55_holder_tray dimensions — DRAFT (not locked)

Source: caliper photos `spectrometer-lab/tmp/sample_holder_tray/IMG_8340–8365.HEIC` (2026-12-19);
feature key `feature_key.jpg`; overview `overview_top.jpg`, `assembled.jpg`.
Units: mm. Part: LS 55 sample-compartment holder tray — purple-anodized formed sheet, L-section.

Status legend: **M** = caliper-measured · **D** = derived from M · **P** = photo estimate (±1–2 mm) · **?** = missing, needs measurement

## Envelope

| Label | Meaning | Value | Status | Photo | Param |
| --- | --- | --- | --- | --- | --- |
| L | overall length (both legs) | 150.0 | M | 8351 | `length` |
| W | main leg width, outside of flange → free edge | 76.78 | M (decimals faint) | 8352 | `main_width` |
| Hf | flange height, outside of main leg → flange edge | ≈32–35 | P | 8352, 8356 | `flange_height` |
| t | sheet thickness | 2.00 | M | 8353 | `thickness` |
| r | inside bend radius | ? | ? | — | `bend_radius` |

## Main leg features (key letters per `feature_key.jpg`)

Photo positions (P) come from keystone-corrected pixel measurement of `overview_top.jpg`
(scale = 150 mm length, ±1–2 mm). "end" = short edge of the 150 mm length; "free" = free edge of main leg.
The pattern is symmetric about L/2 = 75.

| Key | Feature | Size | Location | Status |
| --- | --- | --- | --- | --- |
| A | 2× round hole | Ø ≈ 5.6–5.8 | inner edge–edge **88.16** (M, 8350) → C–C ≈ 93.8 (D); P: 28 from ends, 21.5 from free. 8348 reading 91.80 rejected (inconsistent) | Ø + C–C to confirm |
| B | 2× captive spring stud (fastens tray to instrument) | thread ? | **C–C 129.95** (D). Instrument side, `tmp/supplement_4` (2026-12-20): **index studs** outside edges 135.88 / inside edges 124.02 (M, IMG_8423/8425) → C–C 129.95, Ø 5.93 (D); **quick-release sockets** outside edges 137.x (M, IMG_8427, decimals unreadable), inside edges unreadable (IMG_8426); by eye on the same centres as the index studs (user) → socket Ø ≈ 7 (D, rough). P: 10 from ends, 42 from free | C–C done; thread + Y position to confirm |
| C | angled slot pair, mounts the cuvette block (2 screws, 20 C–C) | 5.64–5.89 × 12.86 (M) | top span 28.78 (M); P: centered at L/2, ≈30 from free; angle ≈ ±45° | center + angle to confirm |
| D | rectangular slot | ≈5.9 × 10 (P) | P: 10 from end, 62 from free | low priority |
| E | round hole | Ø ≈ 6 (P) | P: 10 from other end, 62 from free | low priority |

## Flange features

| Key | Feature | Size | Location | Status |
| --- | --- | --- | --- | --- |
| F | rectangular window | 20.98 along L (M) × 20.91 (M) | P: centered at L/2; height above bend ? | height to confirm |
| G | 3× self-clinching nut | thread ? | P: ≈5–10 from one end; ≈30 and ≈10 from the other; height ? | thread + positions |

## Axis convention (proposed)

- X: along length L (150)
- Y: across main leg (W), +Y toward free edge, Y=0 at flange outer face
- Z: up, main leg bottom face on Z=0; flange rises in +Z at Y=0

## Open questions

See the companion list in the conversation / PR; nothing here is locked until answered.
