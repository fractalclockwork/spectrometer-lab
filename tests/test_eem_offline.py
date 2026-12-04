"""Offline EEM matrix helpers, contour plot, and CLI arg gates."""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


plot_mod = _load("plot_eem_contour", REPO / "scripts" / "plot_eem_contour.py")
run_mod = _load("run_eem_serial", REPO / "scripts" / "run_eem_serial.py")


def test_raman_em_at_350():
    em = plot_mod.raman_em_nm(350.0)
    assert abs(em - 397.0) < 1.0


def test_ex_grid_inclusive():
    assert run_mod._ex_grid(330.0, 370.0, 5.0) == [
        330.0,
        335.0,
        340.0,
        345.0,
        350.0,
        355.0,
        360.0,
        365.0,
        370.0,
    ]
    assert run_mod._parse_ex_list("350, 355", 330.0, 370.0, 5.0) == [350.0, 355.0]


def test_matrix_roundtrip_and_plot(tmp_path):
    rows = []
    for ex in (330.0, 350.0, 370.0):
        for em in range(360, 441, 10):
            guide = plot_mod.raman_em_nm(ex)
            corrected = 1000.0 * max(0.0, 1.0 - abs(em - guide) / 20.0)
            rows.append((ex, float(em), corrected + 50.0, 50.0, corrected))
    matrix = tmp_path / "matrix.csv"
    run_mod._write_matrix_csv(matrix, rows)
    ex_axis, em_axis, z = plot_mod.load_matrix_csv(matrix)
    assert ex_axis == [330.0, 350.0, 370.0]
    assert em_axis[0] == 360.0
    assert len(z) == len(em_axis)
    assert len(z[0]) == 3

    png = tmp_path / "eem-contour.png"
    out = plot_mod.plot_eem_contour(matrix, png, title="Synthetic EEM")
    assert out.is_file()
    assert out.stat().st_size > 1000


def test_run_eem_refuses_without_gates():
    proc = subprocess.run(
        [
            sys.executable,
            str(REPO / "scripts" / "run_eem_serial.py"),
            "--fixture-dir",
            str(REPO / "tests" / "fixtures" / "freepath_happy"),
            "--phase",
            "blank",
        ],
        cwd=REPO,
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 2
    assert "stage2-pass" in proc.stderr.lower()
