# Factory single-position cellholder L2250140: what the LS 55 User's Guide shows

Source: `docs/vendor/PerkinElmer-LS55-Users-Guide.pdf` (also `~/Downloads/`). Page numbers are the guide's printed pages.

- **p. 38, Fig. 17** (`ug_p38_fig17_single_position_cellholder.png`, 268 × 193 px, the only image in the guide):
  - The baseplate is the same formed L-tray we have, with two captive studs and a front flange with two screws.
  - A single black block stands at the centre, turned 45° with a corner toward the door, as our Al block does.
  - The block's sides carry vertical grooves or slots, and two brass water nipples stick up from the top. It is a full-height block, not a short cup.
- **p. 38:** the holder "accepts 12.5 mm square (10 mm pathlength) cuvettes" and is water-thermostattable. Mirrors are built into the block.
- **p. 55:** the mirrors send unabsorbed excitation back through the sample for a second pass, and an "emission mirror" sends light emitted away from the instrument back into it. Together they give about a 2.5× signal gain.
- **p. 56:**
  - The base of the block is Delrin, for thermal isolation from the baseplate, and the cuvette rests on it.
  - A Delrin **pressure bar presses the cuvette back into the mirrored corner**.
- **p. 51, Fig. 31** (`ug_p51_fig31_beam_position.png`):
  - The beam is 9 mm high, and its centre is **13.5 mm "from the base of the cuvette"**. The figure's arrow runs to the cuvette bottom. The text does not say inside or outside base: the difference is about 1.25 mm.
  - It also notes that users may put a **spacer block up to 8 mm thick** under the cuvette to reduce the fill volume.

Mapping to our parts:
- Our Al well block copies the factory layout: corner to the front, fabric pad in place of the pressure bar, cuvette pushed into the front Al corner.
- That front corner is where the factory return and emission mirrors sit. Our two fibre ports are on those same two front faces, which are also the faces a fold-mirror or return-mirror design would use.

## Installed views (LS 55 guide p. 46; the same figures are in the LS 50B guide p. 47)

- **Fig. 24** (`ug_p46_fig24_tray_installed_top.png`, 262 × 186 px): a top-down view of the installed tray with the factory block on it. It is the same tray as ours:
  - captive studs left and right, and a pin in a square slot at the front left (our D)
  - flange at the front
  - The block stands near the centre of the length, turned 45°, with its rear corner toward the two instrument windows and overhanging the tray's free edge. This matches our Al block.
  - `compare_fig24_vs_our_IMG_8418.png` puts the two views side by side.
  - Scaled against the tray, the factory block's plan diagonal is about 0.94 × ours, which gives a side of about 27–28 mm (P).
  - Our tray's A holes are not visible in Fig. 24.
- **Fig. 25** (`ug_p46_fig25_block_installed.png`, 621 × 396 px, the sharpest view):
  - The block stands corner-on in front of the two rear instrument windows, with full-height vertical grooves on its front faces.
  - Two brass barbs on top sit toward the front corner. Their tops are about level with the top of the instrument windows.
- LS 50B guide source: https://ifsc.usp.br/lavfis/wp-content/uploads/2023/04/LS-50B-USerGuide.pdf. It is the same text and figures, with part numbers written L225-0140.

## More photos: LS-50B User's Guide

`ls50b_guide/` holds eight figures from the LS-50B guide (single, stirred and four-position holders,
installed views). The four-position changer top views (Figs. 19, 26) show the wells black throughout.
See `ls50b_guide/README.md`.

## Service documentation search (2026-12-20)

No public service manual or parts list for the LS 50B/55 or the `L2250140` was found.
- Scribd "LS Service Manual" (95 pp., [link](https://www.scribd.com/document/745626313/LS-Service-Manual)): needs login; model and contents not visible.
- Resellers list `L2250140` as "Single Position Water Thermostatted Cell Holder ... included with the instrument" (UVISON, ~£773), with no breakdown into spares.
- A "Spare Standard Mirror" `B0071519` in the 2000 catalog belongs to a Lambda UV/Vis reflectance accessory, not the LS cellholder.
- Official route: Revvity (PerkinElmer) service with the instrument serial number.

What the User's Guides do say about servicing the cellholder (LS 55 guide pp. 39, 45–47, 55–56; same in LS-50B guide):
- Maintenance is cleaning only: mirrors "regularly cleaned with methanol or a non-corrosive solvent"; fluorescent build-up on the mirrors "will increase background levels significantly"; corroded mirrors lose the 2.5× gain.
- Water thermostatting runs **through the cellholder itself**: "made watertight with a sealant that is guaranteed up to 60 °C"; tubing goes to "the cellholder nozzles". No separate snap-on water jacket is described.
- **Datum direction, to re-check:** p. 56 says the Delrin pressure bar "presses the cuvette back into the mirrored corner" and, if attacked, "the cuvette will not be located as firmly on the **rear surfaces** of the cellholder". "Back" and "rear" in this guide mean toward the instrument. Our notes above (and `parts/factory_block.py`) assumed the cuvette is pressed into the **front** corner. Unresolved until the eBay photos show where the pressure bar and mirrors sit.

## High-resolution photo: four-position cellchanger installed (2026-12-20)

Files: `hires_4pos_changer_installed.jpg` (1728 × 1296, found by the user; **source URL to record**),
`hires_4pos_changer_crop.png`, `hires_4pos_changer_wells_zoom.png`. Same view as LS 55 guide Fig. 26
("Positioning the cellchanger").

What the photo shows (user's reading, checked against the crops):
- **Everything is black**: the changer, its top plate, the accessory baseplate and front plate, the compartment.
  Only the two brass water nozzles, slotted screws and captive studs are bare metal.
- **Construction**: a central cross-shaped core carries the two brass nozzles on top (water runs through the core)
  and a numbered top plate (1–4 with arrows). A **formed black sheet cage** with tall, narrow rectangular windows wraps
  the four wells and is screwed to the core with slotted screws. The cage and its windows look like our black
  L-bracket (tall rectangular windows, formed sheet, screws into a block).
- **Springs**: thin bright strips inside wells 2 and 4, and a diagonal strip seen through a side window of well 4,
  fit a **cantilevered leaf spring** on the cage side pressing each cuvette toward the core. The resolution does
  not exclude that some bright strips are the mirrors.
- **Seat**: a solid surface fills the lower part of the cage windows, so the block that carries the cuvette
  (part of the thermostatted assembly) rises to just below the beam window.
- **Datum direction**: if the springs push from the cage toward the core, the cuvette is pressed toward the core,
  i.e. away from the rear instrument windows when a well is in the measuring position, onto the faces where
  the guide puts the mirrors. That supports our **front-corner** datum and the insert's push direction, and reads
  "presses the cuvette back into the mirrored corner" (guide p. 56) as "back onto the mirrored faces" rather
  than "toward the instrument". To confirm with the single-position holder photos.

### Photo estimates from `hires_4pos_changer_installed.jpg` (all **P**, single photo)

Method: pixel coordinates read on zoomed grids. Camera tilt from the cage's top square (affine fit,
horizontal-plane compression k = 0.605 → ~37° down); vertical vanishing point from the cage's converging
vertical edges → focal length ≈ 1145 px (≈74° horizontal FOV, phone-like; the two estimates agree).
Scale: the two quick-release studs on the accessory base (470 px apart in the photo), which engage the
instrument's quick-release sockets. The sockets sit on the same centres as the instrument's index studs (user),
measured at **C–C 129.95 mm** (outside 135.88 / inside 124.02, `tmp/supplement_4`, see `tray/dims.md`).
Depth corrections for the cage top (≈ 15 mm behind the stud line, ≈ 36 mm higher). Uncertainty: about ±3 %
on large sizes, ±1–2 mm on small features.

| Feature | Estimate | Notes |
| --- | --- | --- |
| Cage outer side (square, top) | **≈ 49 mm** (47–50) | two side measurements agree within 3 % |
| Cage height above the accessory base | ≈ 37.5 mm | from the front vertical edge |
| Top-plate cross arm width | ≈ 10.4 mm (7–13) | the arm on the cage side; the core under it may be narrower |
| Well opening, cage corner → arm (top) | ≈ 18.7 mm | 2 × 18.7 + 10.4 ≈ 49 ✓; leaves ≈ 6 mm beside a 12.5 mm cuvette for spring + cage sheet |
| Cage windows | ≈ 6–10 mm wide × 25–27 mm tall | cf. our bracket windows 9.87 × 24.88 |
| Window bottom above base | ≈ 8.8 mm | the seat block surface shows just below it |
| Window centre above base | ≈ 22 mm | with the guide's 13.5 mm beam height → cuvette floor ≈ 8.5 mm above base, matching the visible seat |
| Mirror width | **not resolvable**; best guess ≈ 8–10 mm | must cover the window/beam footprint (6–10 mm wide); fits round ~8 mm mirrors in ports like our Ø7.91, or strips the window's width |

Comparison with our block: our well is ~17 mm square (vs ≈ 18.7 mm per well here), our bracket windows have
the same tall, narrow format, and our Al body (27.7 mm) is close to a single quadrant plus core walls. Consistent
with the single- and four-position holders sharing a well design; not proof.

## Seller listing photo: four-position changer on its tray (2026-12-20)

File: `listing_4pos_changer_on_tray.jpg` (1600 × 1063; LS-50B listing, sold with the sample-compartment frame).
- The changer sits on a **purple-anodized formed tray with the same features as ours**: two captive
  quick-release studs, the rectangular slot with a pin at front left (our D), the pin at front right (our E),
  and a notch in the front flange. Our tray is very likely the factory part.
- The changer's "black" cage is dark purple anodize, like the tray, in this lighting.
- The changer's cable ends in **two round multi-pin plugs**, matching the two round sockets on the frame
  (both plugged in the high-res installed photo). On our instrument (IMG_8418) one of those two positions shows a
  white/translucent disc instead of a socket. Check whether a socket sits under it before buying.
- Wells: dark inner walls with bright vertical strips (mirrors or springs; not resolved); a flat metal tab
  under the cage at the front.
