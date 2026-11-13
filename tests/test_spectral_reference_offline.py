"""Wavelength / wavenumber reference-chart helpers (no instrument)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "plot_spectral_reference.py"


def _load():
    spec = importlib.util.spec_from_file_location("plot_spectral_reference", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_wavenumber_and_stokes_shift():
    mod = _load()
    # 397 nm is the water-Raman guide used with Ex 350 nm.
    assert abs(float(mod.nm_to_wavenumber(397.0)) - 1.0e7 / 397.0) < 1e-6
    shift = mod.stokes_shift_cm(350.0, 397.0)
    assert abs(shift - (1.0e7 / 350.0 - 1.0e7 / 397.0)) < 1e-6
    assert 3300 < shift < 3500


def test_detector_bounds_match_the_published_windows():
    mod = _load()
    assert mod.s5_window(450.0) == 1
    assert mod.s5_window(650.0) == 1
    assert mod.s5_window(651.0) == 0
    assert mod.s5_window(199.0) == 0
    assert mod.r928_window(800.0) == 1
    assert mod.r928_window(900.0) == 1
    assert mod.r928_window(901.0) == 0


def test_write_charts_from_published_series(tmp_path):
    mod = _load()
    paths = mod.write_charts(tmp_path)
    assert [path.name for path in paths] == [
        "wavelength-reference.png",
        "wavenumber-reference.png",
    ]
    for path in paths:
        assert path.stat().st_size > 10_000
