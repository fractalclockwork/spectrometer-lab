# Vendor documentation (not in this repository)

PerkinElmer documents are copyrighted and are **not** shipped with this repository. Everything in
`docs/vendor/` except this README is gitignored. Get copies from the instrument owner, Revvity
(formerly PerkinElmer) support, or the hosts listed below.

## Local files

| File | Document | Part no. / release | Pages | Source of our copy |
| --- | --- | --- | ---: | --- |
| `PerkinElmer-LS55-Users-Guide.pdf` (+ `LS55-Users-Guide.txt`) | LS 55 User's Guide | **09934436 rel. C**, March 2007 | 202 | Original copy; byte-identical (SHA-256) to the WPI and UNLu hosted PDFs |
| `FL WinLab Software User's Guide.pdf` | FL WinLab Software User's Guide | — | 288 | Original copy |
| `PerkinElmer-LS50B-Users-Guide.pdf` (+ `LS50B-Users-Guide.txt`) | LS-50B User's Guide | 0993 4317 rel. A, October 1999 | 208 | [IFSC-USP](https://ifsc.usp.br/lavfis/wp-content/uploads/2023/04/LS-50B-USerGuide.pdf) |
| `PerkinElmer-LS55-LS45-Brochure-2008.pdf` (+ `.txt`) | The LS-55 and LS-45 Fluorescence Spectrometers (brochure) | 2008 | 8 | [laboratory-equipment.com](https://www.laboratory-equipment.com/media/asset-library/l/s/ls-55ls_45_fluorescence_spectrometer_perkinelmer.pdf) |
| `PerkinElmer-UV-FL-Catalog-2000.pdf` (+ `UV-FL-Catalog-2000.txt`) | PerkinElmer UV/Vis, fluorescence, polarimetry catalog pp. 1–39 | ~2000 | 39 | [UCLA](http://www.chem.ucla.edu/~craigim/pdfmanuals/catalogs/Catalog_UV_FLR_PLR%201-39) |

### Other vendors' cuvette holders (`docs/vendor/holders/`)

Ocean Optics CUV-UV (two editions) and SQ1-ALL instructions, Mightex SPC-CVH datasheet, HORIBA Peltier holder sheet and FluoroMax Plus manual (WPI), Agilent Cary Eclipse user's guide (UNT), Shimadzu RF-6000 manual (UNS), Hitachi F-4500 (UCI) and F-7000 (PNPI) manuals. Summary: `docs/reference/cuvette-holder-survey.md`.

### What each adds

- **LS 55 User's Guide**: the primary reference. The "PerkinElmer LS 55 User Manual" on
  ManualsLib, Yumpu and All-Guides is this same document (202 pp.; e.g. "RS232 Commands" on p. 121 in both).
- **LS-50B User's Guide**: same accessory text as the LS 55 guide (the holders are shared), but with
  **more photographs**: single and stirred holders, four-position changer top view, biokinetics,
  installed views. Extracted figures: `cad/reference/factory_L2250140/ls50b_guide/`.
- **Brochure (2008)**: LS-55/LS-45 specifications and the accessory line-up (Peltier, single- and
  four-position thermostatted holders, front surface, plate reader, AS93plus).
- **Catalog (2000)**: LS-50B accessory part numbers and one-line descriptions, e.g. `L2250140`
  "cell holder for a 10 mm pathlength cell, water thermostatted ... included with" the instrument,
  `L2250141` stirred, `L2250134` four-position, `L2250139` microcell adapter.

## Looked for, not obtained (2026-12-20)

| Document | Where it was seen | Status |
| --- | --- | --- |
| LS 45 User's Guide | s4science.at | Server returned HTTP 500 |
| LS 55 / LS 45 brochure (Chilean PerkinElmer site) | perkinelmer.cl | Blocked (522); same brochure obtained elsewhere |
| LS-50B User's Guide (KKU) | ag2.kku.ac.th | Host does not resolve; same guide obtained from USP |
| LS-50B manual (Artisan TG) | artisantg.com | Same LS-50B guide rel. A with dealer pages added; not kept |
| "LS Service Manual" (95 pp.) | Scribd | Needs login; model not confirmed |
| "LS-55DV" | Internet Archive | Unrelated (a Japanese camera-stand manual) |
| L2250140 holder drawing / accessory instruction sheets | — | Not found; PerkinElmer product pages no longer load |

## Citing

Project docs cite printed page numbers (`pp. N`) and optional text-extract line numbers (`txt ~N`)
against these local files. Name the guide when it is not the LS 55 one (e.g. "LS-50B guide p. 41").
