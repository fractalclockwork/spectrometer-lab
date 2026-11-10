"""Published catalog discovery + legacy→§7 sidecar upgrade."""

from __future__ import annotations

import json
from pathlib import Path

from ls55.review import discover_blank_candidates, discover_logged_runs
from ls55.sidecar import finalize_experiment_sidecar

REPO = Path(__file__).resolve().parents[1]


def test_finalize_legacy_sidecar_schema(tmp_path):
    csv_path = tmp_path / "run.csv"
    csv_path.write_text(
        "wavelength_nm,sample_on,blank,corrected\n400,10,1,9\n",
        encoding="utf-8",
    )
    legacy = {
        "passed": True,
        "experiment": "water-raman",
        "series_id": "demo",
        "replicate_kind": "technical",
        "sample": "distilled water",
        "settings": {"ex_nm": 350.0, "em_lo": 380.0, "em_hi": 420.0, "slit_nm": 10.0},
        "blank_csv": str(csv_path),
        "csv": str(csv_path),
        "peaks": [{"guide_nm": 397.0, "observed_nm": 395.0, "observed_intensity": 100.0}],
        "snr": {"snr": 12.0, "peak_nm": 395.0, "peak_intensity": 100.0},
        "warnings": [],
        "errors": [],
    }
    side = finalize_experiment_sidecar(
        legacy,
        repo_root=tmp_path,
        geometry="right_angle_4w",
        script_name="test",
        strip_spectra=True,
    )
    assert side["schema_version"] == "1.0"
    assert side["ls55_optics"]["ex_nm"] == 350.0
    assert side["optical_path_config"]["geometry"] == "right_angle_4w"
    assert side["sample"]["sample_id"] == "distilled water"
    assert side["peaks"][0]["guide_nm"] == 397.0
    assert side["snr"]["snr"] == 12.0
    assert "dark" not in side


def test_discover_includes_vitamin_b(tmp_path):
    vb = tmp_path / "vitamin-b"
    vb.mkdir()
    (vb / "vitamin-b-b6-demo.json").write_text(
        json.dumps(
            {
                "experiment": "vitamin-b",
                "series_id": "x",
                "replicate_kind": "sanity",
                "passed": True,
                "window": "b6",
            }
        )
        + "\n",
        encoding="utf-8",
    )
    runs = discover_logged_runs(tmp_path)
    assert any(r["run_id"] == "vitamin-b-b6-demo" for r in runs)


def test_discover_prefers_published(tmp_path):
    logs = tmp_path / "logs"
    published = tmp_path / "published"
    logs_exp = logs / "water-raman"
    pub_exp = published / "water-raman" / "series1"
    logs_exp.mkdir(parents=True)
    pub_exp.mkdir(parents=True)

    (logs_exp / "water-raman-old.json").write_text(
        '{"experiment":"water-raman","series_id":"old","passed":true}\n',
        encoding="utf-8",
    )
    (pub_exp / "water-raman-new.json").write_text(
        '{"experiment":"water-raman","series_id":"series1","passed":true,'
        '"schema_version":"1.0"}\n',
        encoding="utf-8",
    )
    runs = discover_logged_runs(logs, published_root=published)
    assert runs[0]["run_id"] == "water-raman-new"
    assert any(r["run_id"] == "water-raman-old" for r in runs)


def test_publish_series_script_smoke(tmp_path):
    """Minimal end-to-end publish into a temp tree (not the repo data/)."""
    import subprocess
    import sys

    src = tmp_path / "logs" / "water-raman"
    src.mkdir(parents=True)
    blank_dir = tmp_path / "logs" / "freepath"
    blank_dir.mkdir(parents=True)
    blank_csv = blank_dir / "freepath-blank.csv"
    blank_csv.write_text(
        "wavelength_nm,dark,empty_on\n380,0,1\n382,0,2\n",
        encoding="utf-8",
    )
    (blank_dir / "freepath-blank.json").write_text(
        json.dumps(
            {
                "passed": True,
                "settings": {"ex_nm": 350.0, "slit_nm": 10.0},
                "csv": str(blank_csv),
            }
        )
        + "\n",
        encoding="utf-8",
    )
    run_csv = src / "water-raman-20260101-000001.csv"
    run_csv.write_text(
        "wavelength_nm,sample_on,blank,corrected\n380,10,1,9\n382,12,2,10\n",
        encoding="utf-8",
    )
    (src / "water-raman-20260101-000001.json").write_text(
        json.dumps(
            {
                "passed": True,
                "experiment": "water-raman",
                "series_id": "20260101-0000",
                "replicate_kind": "technical",
                "sample": "distilled water",
                "settings": {
                    "ex_nm": 350.0,
                    "em_lo": 380.0,
                    "em_hi": 420.0,
                    "interval_nm": 2.0,
                    "speed": 120,
                    "slit_nm": 10.0,
                },
                "blank_csv": str(blank_csv),
                "csv": str(run_csv),
                "peaks": [],
                "snr": {"snr": 1.0},
                "warnings": [],
                "errors": [],
            }
        )
        + "\n",
        encoding="utf-8",
    )
    (src / "20260101-0000-summary.json").write_text(
        json.dumps({"series_id": "20260101-0000", "n_matched": 1}) + "\n",
        encoding="utf-8",
    )

    out_root = tmp_path / "published"
    # Monkeypatch SERIES_META via CLI overrides.
    proc = subprocess.run(
        [
            sys.executable,
            str(REPO / "scripts" / "publish_series.py"),
            "--experiment",
            "water-raman",
            "--series-id",
            "20260101-0000",
            "--log-dir",
            str(src),
            "--out-root",
            str(out_root),
            "--no-catalog",
        ],
        cwd=str(REPO),
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr + "\n" + proc.stdout
    dest = out_root / "water-raman" / "20260101-0000"
    assert (dest / "water-raman-20260101-000001.csv").is_file()
    side = json.loads(
        (dest / "water-raman-20260101-000001.json").read_text(encoding="utf-8")
    )
    assert side["schema_version"] == "1.0"
    assert side["artifacts"]["csv"].endswith(
        "water-raman/20260101-0000/water-raman-20260101-000001.csv"
    )
    assert (dest / "blanks" / "freepath-blank.csv").is_file()
    blanks = discover_blank_candidates(
        tmp_path / "logs",
        published_root=out_root,
    )
    assert any(b["name"] == "freepath-blank.csv" for b in blanks)


def test_repo_published_catalog_present():
    catalog = REPO / "data" / "catalog.json"
    assert catalog.is_file()
    data = json.loads(catalog.read_text(encoding="utf-8"))
    experiments = {s["experiment"] for s in data["series"]}
    assert experiments >= {"water-raman", "tonic-water", "vitamin-b"}
    for entry in data["series"]:
        path = REPO / entry["path"]
        assert path.is_dir(), entry["path"]
        assert (REPO / entry["summary_path"]).is_file()
