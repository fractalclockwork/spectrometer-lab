"""Send the reference assembly to a running OCP viewer.

Start the viewer once (leave it running), open http://127.0.0.1:3939/viewer, then re-run this:

    uv run python -m ocp_viewer --port 3939 &
    uv run python show.py            # current well block
    uv run python show.py socket     # new cuvette socket
    uv run python show.py factory    # L2250140 draft
    uv run python show.py 4window    # standard four-window holder draft
    uv run python show.py compact    # QA36-style holder draft
    uv run python show.py keeper     # current block + corner keeper
    uv run python show.py carrier    # current block + one-piece lift-out carrier
    uv run python show.py insert     # current block + 3D-printed corner insert (only part)
    uv run python show.py lasercut   # current block + laser-cut base stack + corner insert + foam

Order matters: the viewer relays each model to the browser page that is open at that moment
and keeps nothing. Sent before the page is open (or before a refresh finishes), the model is
dropped and the page keeps showing the 3D "OCP" logo; just run show.py again.
With no viewer running at all, show() fails with a websocket/port traceback.
"""
import sys

from ocp_viewer import show

import assembly

variant = sys.argv[1] if len(sys.argv) > 1 else "block"   # block | socket | factory | 4window | compact | keeper | carrier | lasercut | insert
parts = assembly.build(variant)
colors = {"tray": "#5b3a5e", "well_block_al": "silver", "well_block_bracket": "#222222",
          "cuvette_socket": "#333333", "four_window_holder": "#2a2a2a", "compact_holder": "#2a2a2a", "compact_spring": "#c0c0c0", "keeper_base": "#e07020", "keeper_top": "#e07020", "carrier": "#e07020", "lc_base": "#2b2b2b", "lc_rim": "#7a3db8", "lc_foam": "#e0b000", "lc_insert": "#404040", "corner_insert": "#404040", "corner_foam": "#e0b000", "factory_metal": "#1a1a1a", "factory_delrin_base": "#e8e4da",
          "factory_pressure_bar": "#e8e4da", "factory_mirrors": "#d0d8ff", "factory_nipples": "#c8a040",
          "cuvette": "#cfe8ff", "beam_excitation": "blue", "beam_emission": "green"}
show(*parts.values(), names=list(parts), colors=[colors[n] for n in parts],
     alphas=[0.5 if n == "cuvette" else 1.0 for n in parts])
