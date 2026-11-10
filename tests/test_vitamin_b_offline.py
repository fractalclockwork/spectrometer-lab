"""Offline vitamin-B window defaults, CLI smoke, and series summary."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

from ls55.plot_spectrum import write_freepath_csv

FIXTURES = Path(__file__).resolve().parent / "fixtures"
REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "run_vitamin_b_serial.py"


def _load_runner():
    spec = importlib.util.spec_from_file_location("run_vitamin_b_serial", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["run_vitamin_b_serial"] = module
    spec.loader.exec_module(module)
    return module


def test_window_b6_defaults():
    optics = _load_runner().resolve_optics("b6")
    assert optics["ex_nm"] == 290.0
    assert optics["em_lo"] == 340.0
    assert optics["em_hi"] == 480.0
    assert optics["slit_nm"] == 5.0
    assert optics["speed"] == 120
    assert optics["primary_guide_nm"] == 370.0
    assert optics["half_window_nm"] == 15.0
    assert optics["guides"] == ((370.0, "Pyridoxine ~370"),)


def test_window_folate_and_visible_defaults():
    runner = _load_runner()
    folate = runner.resolve_optics("folate")
    assert folate["ex_nm"] == 360.0
    assert folate["em_lo"] == 390.0
    assert folate["em_hi"] == 560.0
    assert folate["primary_guide_nm"] == 450.0
    assert [nm for nm, _label in folate["guides"]] == [450.0, 410.0]

    visible = runner.resolve_optics("visible")
    assert visible["ex_nm"] == 530.0
    assert visible["em_lo"] == 560.0
    assert visible["em_hi"] == 650.0
    assert visible["slit_nm"] == 10.0
    assert visible["speed"] == 60
    assert visible["primary_guide_nm"] == 600.0


def test_guide_override_replaces_window_guides():
    optics = _load_runner().resolve_optics("b6", ex=350.0, em_lo=400.0, em_hi=550.0, guide=410.0)
    assert optics["ex_nm"] == 350.0
    assert optics["em_lo"] == 400.0
    assert optics["em_hi"] == 550.0
    assert optics["primary_guide_nm"] == 410.0
    assert optics["guides"] == ((410.0, "Guide ~410"),)


def test_cli_vitamin_b_fixture(tmp_path):
    log_dir = tmp_path / "logs"
    blank_path = tmp_path / "blank.csv"
    blank_wl = [400.0 + 2.0 * i for i in range(76)]
    write_freepath_csv(
        blank_path,
        wavelength_nm=blank_wl,
        dark=[0] * len(blank_wl),
        empty_on=[10.0 + i for i in range(len(blank_wl))],
    )

    proc = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--fixture-dir",
            str(FIXTURES / "freepath_happy"),
            "--stage2-pass",
            "--sample-loaded",
            "--window",
            "b6",
            "--blank",
            str(blank_path),
            "--log-dir",
            str(log_dir),
            "--extract",
            "1 tab/100 mL",
            # freepath_happy only answers Ex 350 / Em from 400 nm.
            "--ex",
            "350",
            "--em-lo",
            "400",
            "--em-hi",
            "550",
            "--guide",
            "410",
            "--half-window",
            "15",
            "--replicate-kind",
            "sanity",
            "--series-id",
            "fixture-test",
            "--timeout",
            "2.0",
            "--motion-timeout",
            "2.0",
            "--scan-timeout",
            "2.0",
        ],
        cwd=str(REPO),
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr + "\n" + proc.stdout
    summaries = list(log_dir.glob("vitamin-b-b6-*.json"))
    assert summaries
    summary = json.loads(summaries[0].read_text(encoding="utf-8"))
    assert summary["passed"] is True
    assert summary["experiment"] == "vitamin-b"
    assert summary["schema_version"] == "1.0"
    assert summary["window"] == "b6"
    assert summary["extract"] == "1 tab/100 mL"
    assert summary["replicate_kind"] == "sanity"
    assert summary["series_id"] == "fixture-test"
    assert summary["clipped"] is False
    assert summary["expected"]["guide_nm"] == 410.0
    assert summary["settings"]["ex_nm"] == 350.0
    assert summary["ls55_optics"]["ex_nm"] == 350.0
    assert summary["csv"]
    assert summary["png"]
    assert summary["peaks"]
    assert summary["peak"] is not None
    assert Path(summary["csv"]).is_file()
    assert Path(summary["png"]).is_file()


def test_summarize_vitamin_b(tmp_path):
    log_dir = tmp_path / "logs"
    log_dir.mkdir()
    rows = (
        ("b6", "sanity", 370.0, 372.0),
        ("b6", "technical", 370.0, 371.0),
        ("b6", "reseat", 370.0, 369.0),
        ("folate", "sanity", 450.0, 448.0),
        ("visible", "sanity", 600.0, 598.0),
    )
    for i, (window, kind, guide, observed) in enumerate(rows):
        payload = {
            "experiment": "vitamin-b",
            "series_id": "demo",
            "window": window,
            "replicate_kind": kind,
            "extract": "1 tab/100 mL",
            "passed": True,
            "clipped": False,
            "settings": {
                "ex_nm": 290.0,
                "em_lo": 340.0,
                "em_hi": 480.0,
                "interval_nm": 2.0,
                "speed": 120,
                "slit_nm": 5.0,
            },
            "peak": {
                "observed_nm": observed,
                "observed_intensity": 10000.0 + 100 * i,
                "delta_nm": observed - guide,
                "guide_nm": guide,
            },
        }
        (log_dir / f"vitamin-b-{window}-20260101-00000{i}.json").write_text(
            json.dumps(payload),
            encoding="utf-8",
        )
    (log_dir / "vitamin-b-other.json").write_text(
        json.dumps(
            {
                "experiment": "other",
                "series_id": "demo",
                "window": "b6",
                "replicate_kind": "technical",
            }
        ),
        encoding="utf-8",
    )

    proc = subprocess.run(
        [
            sys.executable,
            str(REPO / "scripts" / "summarize_vitamin_b.py"),
            "--series-id",
            "demo",
            "--log-dir",
            str(log_dir),
        ],
        cwd=str(REPO),
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr + "\n" + proc.stdout
    out = log_dir / "demo-summary.json"
    assert out.is_file()
    summary = json.loads(out.read_text(encoding="utf-8"))
    assert summary["n_matched"] == 5
    assert summary["extracts"] == ["1 tab/100 mL"]
    assert summary["n_skipped"] == 1
    b6 = summary["by_window"]["b6"]
    assert b6["guide_nm"] == 370.0
    assert b6["by_replicate_kind"]["technical"]["n"] == 1
    assert b6["by_replicate_kind"]["reseat"]["n"] == 1
    assert b6["gate_technical_plus_reseat"]["n"] == 2
    assert summary["by_window"]["folate"]["by_replicate_kind"]["sanity"]["n"] == 1
    assert summary["by_window"]["visible"]["guide_nm"] == 600.0
    assert summary["by_window"]["visible"]["gate_technical_plus_reseat"]["n"] == 0
