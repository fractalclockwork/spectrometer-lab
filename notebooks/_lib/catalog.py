"""Load published (or logs/) experiment series for notebooks."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Optional

import pandas as pd

BRINGUP_SN = "79787"
BRINGUP_FW = "F1"

DEFAULT_GUIDES: dict[str, float] = {
    "water-raman": 397.0,
    "tonic-water": 450.0,
}

VITAMIN_GUIDES_NM: dict[str, float] = {
    "b6": 370.0,
    "folate": 450.0,
    "visible": 600.0,
}


def find_repo() -> Path:
    """Locate repo root (directory containing ``ls55/`` and ``data/`` or ``logs/``)."""
    try:
        import ls55 as _ls55

        repo = Path(_ls55.__file__).resolve().parents[1]
        if (repo / "ls55").is_dir():
            return repo
    except Exception:
        pass
    cwd = Path.cwd().resolve()
    for candidate in (cwd, *cwd.parents):
        if (candidate / "ls55").is_dir():
            if str(candidate) not in sys.path:
                sys.path.insert(0, str(candidate))
            return candidate
    raise RuntimeError("Could not locate spectrometer-lab repo root")


def git_short(repo: Path | None = None) -> str:
    root = repo or find_repo()
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=root,
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
    except Exception:
        return "(unavailable)"


def resolve_path(repo: Path, path: str | Path | None) -> Optional[Path]:
    if path is None:
        return None
    p = Path(path)
    if p.is_file():
        return p
    cand = repo / p
    if cand.is_file():
        return cand
    return p if p.exists() else None


def series_dir(
    experiment: str,
    series_id: str,
    *,
    repo: Path | None = None,
    prefer_published: bool = True,
) -> Path:
    root = repo or find_repo()
    published = root / "data" / "published" / experiment / series_id
    logs = root / "logs" / experiment
    if prefer_published and published.is_dir():
        return published
    if logs.is_dir():
        return logs
    if published.is_dir():
        return published
    raise FileNotFoundError(
        f"No series directory for {experiment}/{series_id} "
        f"(tried {published} and {logs})"
    )


def _settings_from_meta(meta: dict[str, Any]) -> dict[str, Any]:
    return dict(meta.get("settings") or meta.get("ls55_optics") or {})


def _sample_label(meta: dict[str, Any]) -> Any:
    sample = meta.get("sample")
    if isinstance(sample, dict):
        return sample.get("sample_id") or sample.get("solvent")
    return sample


def load_run(
    json_path: Path,
    *,
    repo: Path | None = None,
    default_guides: dict[str, float] | None = None,
) -> dict[str, Any] | None:
    """Load one run sidecar + sibling/artifact CSV into a notebook-friendly dict."""
    root = repo or find_repo()
    guides = default_guides or {**DEFAULT_GUIDES}
    meta = json.loads(json_path.read_text(encoding="utf-8"))
    experiment = meta.get("experiment")
    if experiment not in {"water-raman", "tonic-water", "vitamin-b", "freepath"}:
        return None
    if experiment == "freepath":
        return None

    arts = meta.get("artifacts") or {}
    csv_rel = meta.get("csv") or arts.get("csv")
    csv_path = resolve_path(root, csv_rel) if csv_rel else json_path.with_suffix(".csv")
    if csv_path is None or not csv_path.is_file():
        sibling = json_path.with_suffix(".csv")
        if sibling.is_file():
            csv_path = sibling
        else:
            return None

    df = pd.read_csv(csv_path)
    stamp = json_path.stem.split("-", 2)[-1]
    peaks = meta.get("peaks") or []
    peak0 = peaks[0] if peaks else {}
    review = meta.get("review_analysis") or {}
    peak_block = meta.get("peak") or review.get("peak") or {}
    snr_block = meta.get("snr") or {}
    expected = meta.get("expected") or {}
    settings = _settings_from_meta(meta)
    window = meta.get("window")
    if experiment == "vitamin-b" and window is None:
        # vitamin-b-b6-YYYYMMDD-HHMMSS
        parts = json_path.stem.split("-")
        if len(parts) >= 3 and parts[2] in VITAMIN_GUIDES_NM:
            window = parts[2]

    default_guide = {
        "water-raman": guides.get("water-raman", 397.0),
        "tonic-water": guides.get("tonic-water", 450.0),
        "vitamin-b": VITAMIN_GUIDES_NM.get(window or "", 450.0),
    }.get(experiment, 450.0)
    guide = float(
        peak_block.get("guide_nm")
        or peak0.get("guide_nm")
        or expected.get("guide_nm")
        or default_guide
    )
    observed_nm = peak_block.get("observed_nm", peak0.get("observed_nm"))
    observed_i = peak_block.get("observed_intensity", peak0.get("observed_intensity"))
    delta_nm = peak_block.get("delta_nm")
    if delta_nm is None and observed_nm is not None:
        delta_nm = float(observed_nm) - guide
    obs_max = next((p for p in peaks if p.get("label") == "Observed max"), None)

    blank_csv = (
        meta.get("blank_csv")
        or arts.get("blank_csv")
        or review.get("blank_csv")
    )
    clipped = meta.get("clipped")
    if clipped is None:
        clipped = bool(review.get("clipped"))

    abs_snr = snr_block.get("snr") if isinstance(snr_block, dict) else None
    if abs_snr is None:
        abs_snr = review.get("absolute_snr")

    dilution = meta.get("dilution")
    if dilution is None and isinstance(meta.get("sample"), dict):
        dilution = meta["sample"].get("dilution")
    extract = meta.get("extract")
    if extract is None and isinstance(meta.get("sample"), dict):
        extract = meta["sample"].get("concentration")

    return {
        "run_id": json_path.stem,
        "stamp": stamp,
        "experiment": experiment,
        "window": window,
        "series_id": meta.get("series_id"),
        "replicate_kind": meta.get("replicate_kind") or "other",
        "sample": _sample_label(meta),
        "dilution": dilution or extract,
        "extract": extract,
        "clipped": bool(clipped),
        "max_abs_intensity": meta.get("max_abs_intensity"),
        "guide_nm": guide,
        "peak_nm": observed_nm,
        "peak_intensity": observed_i,
        "delta_nm": delta_nm,
        "crest_nm": (obs_max or {}).get("observed_nm"),
        "crest_intensity": (obs_max or {}).get("observed_intensity"),
        "abs_snr": abs_snr,
        "ex_nm": settings.get("ex_nm", expected.get("ex_nm", 350.0)),
        "slit_nm": settings.get("slit_nm"),
        "speed": settings.get("speed"),
        "interval_nm": settings.get("interval_nm"),
        "em_lo": settings.get("em_lo"),
        "em_hi": settings.get("em_hi"),
        "blank_csv": blank_csv,
        "settings": settings,
        "json_path": json_path,
        "csv_path": csv_path,
        "spectrum": df,
        "meta": meta,
        "source_dir": str(json_path.parent.relative_to(root))
        if root in json_path.parent.resolve().parents
        or json_path.parent.resolve() == root.resolve()
        else str(json_path.parent),
    }


def load_series(
    experiment: str,
    series_id: str,
    *,
    repo: Path | None = None,
    prefer_published: bool = True,
    prefix: str | None = None,
) -> list[dict[str, Any]]:
    """Load all runs for one published (or logs) series."""
    root = repo or find_repo()
    directory = series_dir(
        experiment, series_id, repo=root, prefer_published=prefer_published
    )
    stem_prefix = prefix or experiment
    runs: list[dict[str, Any]] = []
    for path in sorted(directory.glob(f"{stem_prefix}-*.json")):
        if path.name.endswith("-summary.json") or "summary" in path.stem:
            continue
        # Skip blanks/ nested copies if glob ever reaches them
        if "blanks" in path.parts:
            continue
        run = load_run(path, repo=root)
        if run is None:
            continue
        if run.get("series_id") != series_id:
            continue
        runs.append(run)
    return runs


def load_logs_prefix(
    experiment: str,
    *,
    repo: Path | None = None,
    series_id: str | None = None,
    exclude_series: str | None = None,
) -> list[dict[str, Any]]:
    """Load runs from ``logs/<experiment>/`` (e.g. tonic scouts not published)."""
    root = repo or find_repo()
    log_dir = root / "logs" / experiment
    if not log_dir.is_dir():
        return []
    runs: list[dict[str, Any]] = []
    for path in sorted(log_dir.glob(f"{experiment}-*.json")):
        if path.name.endswith("-summary.json"):
            continue
        run = load_run(path, repo=root)
        if run is None:
            continue
        if series_id is not None and run.get("series_id") != series_id:
            continue
        if exclude_series is not None and run.get("series_id") == exclude_series:
            continue
        runs.append(run)
    return runs


def freepath_settings(blank_csv: str | None, *, repo: Path | None = None) -> dict | None:
    if not blank_csv:
        return None
    root = repo or find_repo()
    p = resolve_path(root, blank_csv)
    if p is None:
        return None
    j = p.with_suffix(".json")
    if not j.is_file():
        return None
    data = json.loads(j.read_text(encoding="utf-8"))
    return data.get("settings") or data.get("ls55_optics") or {}


def meta_dataframe(runs: list[dict[str, Any]]) -> pd.DataFrame:
    cols = (
        "run_id",
        "stamp",
        "experiment",
        "window",
        "series_id",
        "replicate_kind",
        "dilution",
        "clipped",
        "guide_nm",
        "peak_nm",
        "peak_intensity",
        "delta_nm",
        "crest_nm",
        "crest_intensity",
        "abs_snr",
        "max_abs_intensity",
        "slit_nm",
        "ex_nm",
    )
    return pd.DataFrame([{k: r.get(k) for k in cols} for r in runs])


def provenance_header(
    runs: list[dict[str, Any]],
    *,
    experiment: str,
    series_id: str,
    assessment_rel: str,
    repo: Path | None = None,
    extra_rows: list[tuple[str, Any]] | None = None,
) -> pd.DataFrame:
    root = repo or find_repo()
    fw = BRINGUP_FW
    if runs:
        st0 = (runs[0]["meta"].get("dark") or {}).get("status") or {}
        if st0.get("revision"):
            fw = st0["revision"]
        # Published sidecars may lack dark; try provenance firmware
        fw = runs[0]["meta"].get("provenance", {}).get("firmware") or fw
    r0 = runs[0] if runs else {}
    blank_paths = sorted(
        {
            str(resolve_path(root, r["blank_csv"]) or r["blank_csv"])
            for r in runs
            if r.get("blank_csv")
        }
    )
    import numpy as np
    import scipy

    rows: list[tuple[str, Any]] = [
        ("Instrument", f"PerkinElmer LS 55, FW {fw}, SN {BRINGUP_SN}"),
        ("Fixture", "DIY Al square-bore block — Gate D open; NOT factory L2250140"),
        ("Experiment", experiment),
        ("Series", series_id),
        ("Assessment", assessment_rel),
        (
            "Optics",
            (
                f"Ex {r0.get('ex_nm')} nm, Em {r0.get('em_lo')}–{r0.get('em_hi')} nm, "
                f"slit {r0.get('slit_nm')} nm, {r0.get('speed')} nm/min, "
                f"step {r0.get('interval_nm')} nm"
            )
            if r0
            else "(no runs)",
        ),
        ("Sample", r0.get("sample")),
        ("Dilution / extract", r0.get("dilution") or r0.get("extract")),
        ("Blank CSVs", "; ".join(blank_paths) if blank_paths else "(none)"),
        ("n runs", len(runs)),
        ("Data root", r0.get("source_dir") if r0 else ""),
        ("Intensity unit", "blank-subtracted PMT counts (no Em spectral correction)"),
        ("Brochure claims", "DIY usefulness only — not factory validation"),
        ("Software", f"numpy {np.__version__}, scipy {scipy.__version__}, pandas {pd.__version__}"),
        ("Git", git_short(root)),
    ]
    if extra_rows:
        rows.extend(extra_rows)
    return pd.DataFrame(rows, columns=["Field", "Value"])
