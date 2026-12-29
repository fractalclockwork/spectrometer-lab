# Biokinetics Cell Holder with Event Button (`L225-0145`)

December 29, 2026 | Description, use, care, and bench results for the PerkinElmer LS 50B Biokinetics accessory on the LS 55

The Biokinetics accessory is a single-position cuvette holder with a water jacket, a magnetic stirrer, a temperature sensor, and an **Event** button that marks when a reagent is added. PerkinElmer sold it for the LS 50B as `L225-0145` and for the LS 55 as `L2250145`; these are the same part number. One was fitted to our LS 55 on 2026-12-28 and is the holder for all work from now on. It replaces the aluminum blocks used for bring-up, and it closed Gate D (cuvette seating and holding) on 2026-12-29. The button works, and the temperature sensor responds to heat but is not calibrated. The stirrer and circulating water have not been tested.

Sources: LS 55 User's Guide rel. C, printed pages cited as `p. N`; the LS-50B guide has the same description on pp. 42–43. Obtain both per [../vendor/README.md](../vendor/README.md). Bench results come from the `ls55-driver` repository (`PROGRESS.md`, campaigns of 2026-12-28).

---

## 1. Our unit

![Black holder on its bracket, seen from the front: the cell block with two brass hose barbs stands behind a front plate with an orange square button labelled Event](../images/s-l960.jpg)

*Front view. The Event button is on the front plate, so it can be pressed with the sample compartment shut. The two brass barbs on the cell block are for circulating water.*

| Photo | Shows |
| --- | --- |
| [s-l1600a.jpg](../images/s-l1600a.jpg) | Cell block from above: cuvette well, mirror in the well, water barbs |
| [s-l1600b.jpg](../images/s-l1600b.jpg) | Side of the cell block: optical window and slotted screw |
| [s-l1600c.jpg](../images/s-l1600c.jpg) | Underside: back of the Event switch and the cable wiring |
| [s-l1600.jpg](../images/s-l1600.jpg) | Round multi-pin plug on the accessory cable |

PerkinElmer's own picture is [Fig. 20 of the LS-50B guide](../../cad/reference/factory_L2250140/ls50b_guide/ls50b_p42_fig20_biokinetics.png). The plug's pinout is not in either guide and has not been traced.

## 2. Published specification

| Property | Value | Source |
| --- | --- | --- |
| Cuvette | 12.5 mm square outside, 10 mm path | p. 41 |
| Temperature sensor | In the cell block, not in the sample; range 0–100 °C | p. 42; 2000 catalog |
| Temperature control | Circulating water from an external bath (not included) | p. 41; 2000 catalog |
| Water-jacket sealant | Guaranteed to 60 °C; may leak above that | p. 45 |
| Stirrer | Magnetic: off, low, or high | pp. 50, 157 |
| Mirrors | Two, built into the block; about 2.5 times more signal together | p. 55 |
| Alignment | None needed | p. 41 |
| Base and pressure bar | Delrin | p. 56 |
| Supplied with | Six stirrer bars | 2000 catalog |

## 3. Use

**Fitting.** Plug the cable into the accessory socket. The LS 55 detects plug-in accessories as they are connected, so it does not need a power cycle.

**Water (pp. 45–46).** Route the tubing through the two ports under the sample-area door, around the outside of the bracket, and onto the barbs. Secure it with cable ties or clamps. Below 15 °C the cuvette can fog; purge the sample area with dry air.

**Stirring (pp. 41, 50).** Without stirring, temperature differences of 1 °C can build up inside the cuvette. Use *low* for delicate cells and *high* to keep a sample suspended or at an even temperature. *High* is not meant for rapid mixing: a vortex puts bubbles in the beam. Moulded plastic cuvettes often have a curved floor that stops a plain bar; use a flat round stirrer with a cross or vane on top.

**Event button (p. 42).** Press it as the reagent goes in. In FL WinLab, turn on *Show Timed Events* to see the marker. Over RS-232 the mark is a `!` on the data (section 4). A contact closure between *Event Mark* and *OVA* on the rear terminal block does the same job (p. 32).

## 4. RS-232 commands

| Command | Effect with this holder | Page |
| --- | --- | --- |
| `$RD time` | Returns `ex,em,temp,intensity`. The temperature is asterisks if no holder is detected; `!` after the intensity means the button was pressed during the reading | 145 |
| `$SC` | Scan points carry the same `!` mark | 134 |
| `$TP` | Returns the block temperature, or error `0100` if no sensor is fitted | 155 |
| `$TO offset` | Reads the temperature offset, or sets it (integer, 0–50). **Setting it changes the calibration** | 155 |
| `$SF code` | Stirrer: `0` off (power-on default), `1` low, `2` high | 157 |
| `$AF` | Lists the fitted accessories | 152 |

With the holder fitted, our unit reports `$AF` = `0,0,1,1,0,0,1,1,0,0,0,0,0`. Compared with the usual `0,0,1,1,0,0,0,0,0,0,0,0,0`, the stirrer flag (7) and temperature-controller flag (8) are set. The cell-holder flag (5) stays at 0. Software that checks `$AF` for an exact match must allow for this.

## 5. Bench results, 2026-12-28 and 2026-12-29

| Test | Result |
| --- | --- |
| Event button, 3 cued presses during `$RD 0.5` | All 3 marked; no false marks in the 24 readings with hands off |
| Time resolution with `$RD 0.5` | About 1 s (one reading every 1.07 s) |
| Time resolution during a scan at 240 nm/min | 25 ms; presses 100 ms apart were told apart |
| Holding the button down | Not tested. Presses of about 1 s gave one mark each, so a hold may look the same as a tap |
| Temperature sensor, hot water added to the block (2026-12-29) | **Responds:** 8.9 °C to 11.9 °C within about 40 s, most of it in 14 s, then slow cooling. No leaks noted |
| Temperature sensor, accuracy | **Not calibrated.** On 2026-12-28 it read a constant 10.2 °C in a room at about 18.9 °C, with no water connected |

Water Raman, compared with our aluminum holder (series of 2026-12-21, same settings):

| | Biokinetics | Aluminum |
| --- | ---: | ---: |
| Net Raman counts, cuvette left in place | 12,099 | 5,197 |
| Net Raman counts, cuvette reseated each time | 12,832 | 5,071 |
| SNR at 450 nm, cuvette left in place | 163 ± 28 | 104 ± 33 |
| SNR at 450 nm, cuvette reseated each time | 164 ± 25 | 116 ± 25 |
| Peak position scatter on reseating (sd) | 0.55 nm | 1.14 nm |
| Background with water | 320 counts | 103 counts |

The signal is 2.3–2.5 times higher, close to the 2.5 times PerkinElmer gives for the mirrors, though we have not tested the mirrors on their own.

With no cuvette, or an empty one, the background was 3,509 and 4,877 counts, more than ten times the background with water. **Do not subtract an empty-holder scan as a blank;** use a cuvette of water or solvent.

## 6. Care

- **Mirrors (p. 55):** clean them regularly with methanol or another non-corrosive solvent. Corroded mirrors can cost up to a factor of 2.5 in signal, and fluorescent residue on them raises the background.
- **Spills (p. 56):** wash off with methanol or a non-corrosive solvent. Delrin resists most solvents but is attacked by aggressive ones and by acids such as 0.1 M perchloric acid. A damaged pressure bar holds the cuvette less firmly, which makes signals less repeatable.

## 7. Still to do

- [x] Check that the temperature sensor responds (2026-12-29).
- [ ] Calibrate the sensor against a thermometer once the circulation pump and heater/chiller are here. Until then, do not report holder temperatures. The guide calibrates through the FL WinLab Status application (p. 42).
- [ ] Check the inventory for tubing, then leak-test the water jacket under circulation before using it inside the instrument. One hand fill showed no leaks.
- [ ] Get a stirrer (none on hand), then test both speeds.
- [ ] Find out whether a held button can be told from a short press (`event-hold` method in `ls55-driver`).
