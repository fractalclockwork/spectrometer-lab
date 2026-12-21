# Cuvette Holder Survey: 4-Window Holders and Fluorometer Cell Holders

December 20, 2026 | Desk research | Context: choosing what replaces or upgrades the LS 55 well block

Goal: find out what a "normal" fluorescence cuvette holder is made of, how it locates and holds the
cuvette, what it does with reflections, and how it is used, from sources other than our own block.
Only what a source states is recorded; **not stated** means the source is silent. Figures are in
`cad/reference/holder_survey/`; source PDFs (gitignored) in `docs/vendor/holders/`.

## 1. Survey table

| Holder | Body / finish | How the cuvette is located and held | Reflectors | Other | Source |
| --- | --- | --- | --- | --- | --- |
| **PerkinElmer L2250140** (LS 50B/55 standard) | Black block; **Delrin base** (thermal isolation); water-thermostatted | Delrin **pressure bar presses the cuvette back into the mirrored corner** | **Built in**: excitation return + emission mirror, ~2.5× together | Beam 9 mm tall, centre 13.5 mm above cuvette base; "needs no alignment" | LS 55 guide pp. 38, 51, 55–56; LS-50B guide pp. 39, 56–57 |
| PerkinElmer 4-position changer | Black throughout (photos, top view into wells) | not stated | not stated | | LS-50B guide Figs. 19, 26 |
| **HORIBA FluoroMax Plus** single/dual/4-position thermostatted, Peltier 1/4-position | Black (all photos) | not stated in manual; HORIBA store: holder "aligns the cuvette", warns **not to over-tighten** | none mentioned | Manual names **"influence of the sample holder"** as a spectral artefact, removed by a **blank scan** | FluoroMax Plus manual rev G pp. 88–90, 185–188 |
| **Agilent Cary Eclipse** single cell holder (standard) | Black (photo) | Cuvette held by **spring tension of the holder** ("you will have to push the cuvette down because of the tension"); **cell lifter / height adjuster**; **pitch adjustment screw** | none mentioned | Aligned with a fluorescent sample (anthracene) using the Align application | Cary Eclipse user's guide pp. 22–24 |
| **Shimadzu RF-6000** | not stated | not stated | Standard holder: none. Optional **"High sensitivity cell holder" S204-26841-01: 2–3× "by utilizing the reflection effect of excitation light and fluorescent light with a reflective mirror"** | Thermostatted single (with stirrer) and four-cell holders | RF-6000 manual, options table |
| **Hitachi F-7000 / F-4500** | not stated | not stated | Optional "High sensitivity cell holder" 5J0-0124 (F-7000 product page) | Constant-temperature holder 650-0150 (F-4500) | Hitachi product page; F-4500 manual §E.3 |
| **Ocean Optics CUV-UV** (fibre, 1 cm) | **"Base material: aluminum"**; current photo shows black holder on blue base | **Two ball-plunger screws**: "tighten until the ball contacts the cuvette and starts to compress. Do not over-tighten" | none | SMA collimating-lens ports, filter slot ≤ 6 mm, water-thermostat base, beam height (Z) 15 mm | CUV-UV instructions (2011, 2025) |
| **Ocean SQ1-ALL "Square One"** | "Base material: aluminum"; interior black hard-anodized (Ocean product text) | "Snugly hold[s] 1-cm square cuvettes **without user adjustment**" | **74-MSP mirror screw plugs**: 7.5 mm UV-enhanced Al mirrors that screw into unused lens ports to return excitation and collect fluorescence | Unused ports closed with **aluminum caps**; integrated light-tight cover | Square One quick start (Rev B) |
| **Avantes CUV-FL-UV/VIS** | Cover: black anodized Al with **black PE insert** | not stated | **2 × SiO₂-coated Al mirrors** opposite the two lenses (at 90°) | Filter slot ≤ 5 mm | Avantes product table |
| **Thorlabs CVH100** | **Aluminum, black anodized**; stainless collimator | Exploded view labels a **set screw**; retention not described in text | Table lists "mirrors (side port)" as an accessory option | Windows: input 9 × 14 mm, output Ø12 mm, side Ø9 mm; SM1 ports, 30 mm cage; beam 8.5 mm above cuvette bottom | CVH100 manual v1.1 (2011); Thorlabs catalog |
| Mightex SPC-CVH-10 | Black anodized (photo) | not stated | not stated | Drawing in datasheet | Mightex datasheet |
| Patent **US4208127** (cuvette holder) | — | Aperture with **notches at the cuvette's four vertical edges**; cuvette "held only at its corners" | — | Purpose: window faces never touch the holder, so contaminants are not passed to the windows | [US4208127](https://patents.google.com/patent/US4208127) |

## 2. What is consistent across sources

1. **Black everywhere, except deliberate mirrors.** Every fluorometer-OEM holder pictured (PerkinElmer,
   HORIBA, Agilent) and every fibre holder with a stated finish (Thorlabs, Mightex, Avantes, Ocean Square One
   interior) is black. Reflective surfaces appear only as **specified mirrors** placed opposite the excitation
   entry and the emission exit.
2. **Bare aluminum appears only as "base material"** on Ocean's fibre holders (CUV-UV), whose light paths are
   lens tubes and ports rather than open walls. No source shows a bare-Al wall facing the sample in a
   fluorometer holder.
3. **Mirrors are an option or a feature, with a stated gain.** PerkinElmer builds them into the standard
   holder (~2.5×); Shimadzu and Hitachi sell a separate "high-sensitivity" mirrored holder (2–3×); Ocean
   and Avantes add mirror plugs or coated mirrors in unused ports. Literature: 3.5× with two mirrors (Itoh 2006),
   with non-linearity at high concentration ([holder-stray-light-literature.md](holder-stray-light-literature.md)).
4. **Locate on fixed surfaces, preload with a compliant element.** Pressure bar into a corner (PerkinElmer),
   ball plungers (Ocean CUV-UV), holder spring tension (Agilent), snug fit (Square One), set screw
   (Thorlabs, unclear). Several warn against over-tightening.
5. **Keep windows off the holder where possible.** US4208127 holds cuvettes only at the corners. Vendors do
   not document their contact geometry.
6. **Operation:** blank with the same holder (HORIBA); unused ports capped or fitted with mirrors (Ocean);
   height and pitch adjustment, then alignment with a fluorescent sample (Agilent); light-tight cover
   (Ocean, Avantes); thermostatting is standard on OEM holders.

## 3. What this says about our block

- Our Al L-body with **two Ø7.91 ports and tapped hole patterns** on its two front faces looks like the
  **fibre-holder family** (CUV-UV, Square One, CVH100), where ports take collimators, caps or mirror plugs,
  more than like the black OEM block it replaced. A bare-Al corner pressed against the cuvette windows has
  no counterpart in any source found.
- Its front corner sits where PerkinElmer puts the mirrors. Options consistent with the survey:
  (a) black corner + mirrors in the ports (Square One / Avantes pattern),
  (b) black corner, ports capped black (plain holder, like the Shimadzu/Hitachi standard),
  (c) corner-only contact (relief pockets, US4208127 pattern) with either.
- The corner insert (exact constraint + compliant preload) matches the common locating practice.

## 4. Open questions and leads

- **Our ports:** are they threaded (thread size and pitch)? What do the 6-hole and 4-hole patterns match
  (SMA adapters, SM05/SM1, a vendor's lens mount)? Caliper + thread gauge would identify the family.
- **eBay seller photos** of an L2250140 (requested): contact surfaces and mirror size/position.
- Not obtained: Quantum Northwest qpod / qpod 2e manual (hosts blocked), Thorlabs CVH100 drawings, HORIBA
  and Shimadzu holder construction details, LS 45 User's Guide.
- Open-hardware fluorometer papers with cuvette holders (abstract-level only so far): qByte
  ([PLoS Biol 2025](https://pubmed.ncbi.nlm.nih.gov/40435312/)), handheld spectrometer
  ([SAA 2022](https://pubmed.ncbi.nlm.nih.gov/36375287/)), 3D-printed flow-through cuvette insert
  ([Talanta 2018](https://pubmed.ncbi.nlm.nih.gov/30172528/)).
- A cheap reference holder (Thorlabs CVH100 or a Square One) could be measured directly if desk research stalls.
