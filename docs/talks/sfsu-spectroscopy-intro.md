# SFSU Spectroscopy Engineering Lab — five-minute introduction

Open [sfsu-spectroscopy-intro.html](sfsu-spectroscopy-intro.html) in a browser. Arrow keys or space advance. Press `n` for the notes under the current slide, `f` for fullscreen.

The beats below sum to **5:20**. Slides 2, 3, and 7 are the dense ones. If the room is strict about five minutes, say the glitch classes as one sentence and drop the console offer at the end.

Claims stay inside the bench record. Water Raman and tonic are DIY-fixture results. The tablet bands are candidates until a pure-compound control. The visible window (Ex 530 nm) has not been run.

The paragraphs below are the same words as the notes in the deck.

---

## 1. What this is — 0:25 (through 0:25)

This is a PerkinElmer LS 55, firmware F1, serial 79787 — xenon flash, standard photomultiplier. We drive it with our own Python host over RS-232. So far the job has been to prove the optical path on a homemade holder, then record aqueous spectra we can stand behind.

## 2. Serial signalling — 0:50 (through 1:15)

The first job was the serial link. A scope on DB25 pin 2 read 9600 baud, 8N1. The manual calls the port DCE, and a normal modem cable returned no bytes. The pin table in that same manual is the cable that works: host 3 to instrument 3, 2 to 2, ground 5 to 7. The instrument then holds every record until we send DC1. Software and hardware flow control stay off, or the operating system eats that byte. Two corruptions had different causes. A `0x01` at byte 57 of every status record is a firmware quirk, and we parse it. A sporadic `0xb5` came from a long cable on an FTDI adapter, about nine times in a hundred transactions, and was gone on a Prolific adapter with a short cable: zero in ninety.

## 3. Commands and instrument operations — 0:50 (through 2:05)

Commands are a dollar sign, two letters, and a carriage return. A reading comes back as three records: status `0000`, a DEL-prefixed payload, then a final `0000`. One command at a time; `0110` means busy. On 28 October we proved that with an empty compartment: identity and a healthy memory check, shutter, bounded wavelength and slit moves, then emission scans. On this firmware, `$ES 0` is lamp on and `$ES 1` is lamp off, and power-up leaves the lamp on. The host closes it and checks the readback before the door opens. Empty scans sat on a dark floor of about one count and showed both orders of Rayleigh scatter at 350 nm. That same code now drives an operator console: status, staging, a live scan, and abort.

## 4. Ray’s quartz cuvette — 0:30 (through 2:35)

Ray loaned us this four-window UV quartz cell, 12.5 millimeters square. It is what makes 350 nanometer excitation possible. It sits loose in an aluminum bore about 17 millimeters across, and the block is still unfastened. Wavelength on a good seat is usable. Intensity still moves when we lift the cell and reseat it. Brochure sensitivity, 500 to 1, and the ±1 nanometer spec, stay open until that seat is fixed.

## 5. Water Raman — 0:50 (through 3:25)

On 3 November we put distilled water in that cell. Excitation 350, emission 380 to 420, 10 nanometer slits. The water O–H Raman band should sit near 397. Across the calibration set the peak was 394.6, plus or minus 2.7 nanometers. Absolute-peak signal to noise was about 123, roughly four times under the brochure, which we expect without the factory return mirrors. The left panel is a good seat: a clear residual hump at 396. The right panel is a weak reseat: the hump is almost gone, even though the wavelength is still near the guide. The lamp, both monochromators, and the photomultiplier are alive. The mechanics are the limit.

## 6. Tonic water — 0:40 (through 4:05)

The same afternoon we tried quinine in grocery tonic. Neat tonic, a one-to-two dilution, and about one-to-ninety all clipped the converter at 999999. At about one part in 450, excitation 350, five-nanometer slits, emission 400 to 550, the series is unclipped. The band peaks at 447 plus or minus 5 nanometers, against a 450 guide. Intensity sits near 127 thousand counts and barely moves until we reseat the cell. Fluorescence mode works. Dilution is the practical knob on this mixer.

## 7. Vitamin tablet — 0:55 (through 5:00)

This morning, one B6, folic acid, and B12 tablet, light red in water, with a matched water blank in the same cell. Fourteen scans passed, none clipped. For the B6 window we excited at 290, so water Raman sits near 322, off the 370 guide. The band is broad: annotated local max 384 on every run, top of the sanity scan near 402. Leave the cell alone and the intensity stays near 15 thousand. Reseat it and the same band runs from about 12 thousand to 44 thousand. The folate window, excitation 360, is weaker: 437 plus or minus 1 nanometer against a 450 guide, about 3.4 thousand counts undisturbed, with a Raman shoulder still in the window. Both stay candidate bands until a pure compound is in the cell. The 530 nanometer window, for B12 or the red dye, is not run yet.

## 8. Where it stands — 0:20 (through 5:20)

Link, motion, shutter, and detector are in hand. Three samples show a band near the guide. The open limit is the seat: fasten the block, sleeve the cell, then the visible window, and only then dilution or quenching. Happy to open the console afterward.
