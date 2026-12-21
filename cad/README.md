# LS 55 sample-compartment CAD (build123d)

Reference geometry for the LS 55 sample compartment: the holder tray, the current Al well block,
the cuvette, and the beam axes. It exists to design (1) fold-mirror holders and (2) a machined
cuvette socket (black PEEK or Al) that replaces the current well block on the same tray mount.

```bash
cd cad
uv run python build.py   # checks + STEP/STL/SVG into out/
uv run python -m ocp_viewer --port 3939 &   # once: browser viewer at http://127.0.0.1:3939/viewer
uv run python show.py    # send the assembly to the open viewer (add `socket`, `factory`, `4window`, `compact`, `keeper`, `carrier`, `lasercut` or `insert` for the other variants)
```

| File | Content |
| --- | --- |
| `parts/tray.py` | tray, installed orientation; **defines the assembly frame** |
| `parts/well_block.py` | current Al L-body + black bracket; **beam datum from the fibre-port centres** |
| `parts/cuvette.py` | 12.32 × 45.01 cuvette |
| `parts/cuvette_socket.py` | **DRAFT** one-piece replacement socket: same M4 pattern, pocket on the beam datum, 1/8" corner reliefs |
| `parts/factory_block.py` | **DRAFT** PerkinElmer L2250140 block from the User's Guide (Fig. 17 photo + text); most sizes assumed |
| `parts/four_window_holder.py` | **DRAFT** standard four-window holder: 4 identical 10 x 12 windows on the beam, Z-height 15, M3 ball plungers, same M4 pattern and envelope |
| `parts/corner_keeper.py` | **DRAFT** drop-in for the CURRENT block (replaces cup + fabric): floor spacer + top collar with flexure fingers holding the cuvette in the Al corner, on the beam |
| `parts/corner_keeper.py` `carrier()` | **DRAFT** one-piece lift-out carrier for the CURRENT block, machined from black PEEK: base + collars joined by a rear-corner column outside both window light paths, four integral flexure fingers (1/8" cutter from the bracket sides), handle tab |
| `parts/corner_insert.py` | **DRAFT, current direction** 3D-printable corner insert for the CURRENT block, the only part: taped in the rear corner with double-sided foam tape (mount + spring), two wedge nubs on the cuvette's rear edge; cuvette on the Al floor. Print STL `out/ls55_corner_insert_print.stl` |
| `gauges.py` | Fit gauges: the corner insert at installed tape thickness 0.6 / 0.8 / 1.0 mm, value engraved on the +Y back face; `uv run python gauges.py` -> `out/gauges/` |
| `parts/lasercut_keeper.py` | **DRAFT** keeper for the CURRENT block: laser-cut acrylic base + rim (foot locator, glued in one jig) + a triangular corner insert taped to the bracket with double-sided foam tape (the springs), two wedge nubs on the cuvette edge; DXFs in `out/lasercut/` |
| `parts/compact_holder.py` | **DRAFT** QA36-style holder: 40 tall, 14.5 pocket, front-corner leaf spring pushes the cuvette into the rear datum corner on the beam, four 8 x 18 slots, same M4 pattern, rear chamfer kept |
| `render_compare.py` | matplotlib renders of the assembly next to reference photos -> `reference/well_block/compare_IMG_8418_8416_vs_cad.png`; `uv run python render_compare.py` |
| `assembly.py` | mates + beam rods (excitation rear-left → front-right, emission → rear-right) |
| `reference/*/dims.md` | caliper/photo ledger, every value tagged M / D / P / ? |

Frame: X along the tray (0 at mid-length, + to the right seen from the door), Y from the flange
outer face toward the instrument, Z up from the tray top.

Beam datum: the two fibre-port axes (Ø7.91) cross 16.23 / 16.43 mm from the Al outer faces,
27.47 mm above the block bottom (23.51 + r from the bottom, 18.13 + r from the top; they agree).

Values tagged P (photo estimate, ±1–2 mm) still drive the block's placement on the tray
(slot pair C position and angle, mount-hole layout). Verify them before cutting metal.

## Lessons

See `RETROSPECTIVE.md` (design path, what went well/badly, manufacturing and tolerance lessons) and the project skills `.claude/skills/fixture-reverse-engineering` and `.claude/skills/fixture-fabrication-design`.
