#!/usr/bin/env python3
"""Compare water-Raman baseline vs new-holder cuvettes A/B (SNR + reproducibility).

Reads published CSVs/JSON under data/published/water-raman/, computes absolute
and continuum-contrast SNR, writes PNG figures for the Dec 2026 assessment.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Optional

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from ls55.review import compute_contrast_snr, compute_wing_continuum_residual

GUIDE_NM = 397.0
NOISE_LO = 410.0
NOISE_HI = 420.0
HALF_WINDOW = 8.0

SERIES: dict[str, dict[str, Any]] = {
    "baseline": {
        "label": "Baseline 20261103-1629",
        "short": "Baseline",
        "dir": REPO_ROOT / "data/published/water-raman/20261103-1629",
        "color": "#64748b",
    },
    "cuvA": {
        "label": "Cuvette A 20261203-155035-cuvA",
        "short": "A",
        "dir": REPO_ROOT / "data/published/water-raman/20261203-155035-cuvA",
        "color": "#0f766e",
    },
    "cuvB": {
        "label": "Cuvette B 20261203-161208-cuvB",
        "short": "B",
        "dir": REPO_ROOT / "data/published/water-raman/20261203-161208-cuvB",
        "color": "#b45309",
    },
}


@dataclass
class RunMetrics:
    series_key: str
    file_stem: str
    replicate_kind: str
    peak_nm: Optional[float]
    intensity: Optional[float]
    absolute_snr: Optional[float]
    contrast_snr: Optional[float]
    residual_delta_i: Optional[float]
    residual_peak_nm: Optional[float]


def _mean_std(values: list[float]) -> tuple[Optional[float], Optional[float]]:
    if not values:
        return None, None
    mean = sum(values) / len(values)
    if len(values) == 1:
        return mean, 0.0
    var = sum((v - mean) ** 2 for v in values) / (len(values) - 1)
    return mean, math.sqrt(var)


def _cv_pct(mean: Optional[float], std: Optional[float]) -> Optional[float]:
    if mean is None or std is None or mean == 0:
        return None
    return 100.0 * std / abs(mean)


def _peak_from_sidecar(data: dict[str, Any]) -> tuple[Optional[float], Optional[float]]:
    for peak in data.get("peaks") or []:
        guide = peak.get("guide_nm")
        if guide is None:
            continue
        if abs(float(guide) - GUIDE_NM) <= 0.5:
            return float(peak["observed_nm"]), float(peak.get("observed_intensity") or 0.0)
    peak = data.get("peak") or {}
    if peak.get("observed_nm") is not None:
        return float(peak["observed_nm"]), float(peak.get("observed_intensity") or 0.0)
    snr = data.get("snr") or {}
    if isinstance(snr, dict) and snr.get("peak_nm") is not None:
        return float(snr["peak_nm"]), float(snr.get("peak_intensity") or 0.0)
    return None, None


def _absolute_snr_from_sidecar(data: dict[str, Any]) -> Optional[float]:
    snr = data.get("snr")
    if isinstance(snr, dict) and snr.get("snr") is not None:
        return float(snr["snr"])
    ra = data.get("review_analysis") or {}
    abs_snr = ra.get("absolute_snr")
    if isinstance(abs_snr, dict) and abs_snr.get("snr") is not None:
        return float(abs_snr["snr"])
    if isinstance(abs_snr, (int, float)):
        return float(abs_snr)
    return None


def _load_corrected_csv(path: Path) -> tuple[list[float], list[float]]:
    wl: list[float] = []
    corr: list[float] = []
    with path.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            wl.append(float(row["wavelength_nm"]))
            corr.append(float(row["corrected"]))
    return wl, corr


def collect_runs(series_key: str, series_dir: Path) -> list[RunMetrics]:
    rows: list[RunMetrics] = []
    for json_path in sorted(series_dir.glob("water-raman-*.json")):
        if json_path.name.endswith("-summary.json"):
            continue
        data = json.loads(json_path.read_text(encoding="utf-8"))
        if data.get("passed") is False:
            continue
        csv_path = json_path.with_suffix(".csv")
        if not csv_path.is_file():
            recorded = data.get("csv") or (data.get("artifacts") or {}).get("csv")
            if recorded and (REPO_ROOT / recorded).is_file():
                csv_path = REPO_ROOT / recorded
            elif recorded and Path(recorded).is_file():
                csv_path = Path(recorded)
            else:
                continue
        wl, corr = _load_corrected_csv(csv_path)
        wing = compute_wing_continuum_residual(
            wl,
            corr,
            left_wing=(380.0, 386.0),
            right_wing=(410.0, 420.0),
            peak_search=(GUIDE_NM, HALF_WINDOW),
        )
        contrast: Optional[float] = None
        if wing.residual_peak_delta_i is not None:
            contrast = compute_contrast_snr(
                wing.residual,
                wing.wavelength_nm,
                residual_peak_delta_i=float(wing.residual_peak_delta_i),
                noise_lo_nm=NOISE_LO,
                noise_hi_nm=NOISE_HI,
                guide_nm=GUIDE_NM,
                half_window_nm=HALF_WINDOW,
            )
        peak_nm, intensity = _peak_from_sidecar(data)
        rows.append(
            RunMetrics(
                series_key=series_key,
                file_stem=json_path.stem,
                replicate_kind=str(data.get("replicate_kind") or "other"),
                peak_nm=peak_nm,
                intensity=intensity,
                absolute_snr=_absolute_snr_from_sidecar(data),
                contrast_snr=float(contrast) if contrast is not None else None,
                residual_delta_i=(
                    float(wing.residual_peak_delta_i)
                    if wing.residual_peak_delta_i is not None
                    else None
                ),
                residual_peak_nm=(
                    float(wing.residual_peak_nm)
                    if wing.residual_peak_nm is not None
                    else None
                ),
            )
        )
    return rows


def _kind_rows(rows: list[RunMetrics], kind: str) -> list[RunMetrics]:
    return [r for r in rows if r.replicate_kind == kind]


def stats_block(rows: list[RunMetrics]) -> dict[str, Any]:
    peaks = [r.peak_nm for r in rows if r.peak_nm is not None]
    ints = [r.intensity for r in rows if r.intensity is not None]
    abs_snrs = [r.absolute_snr for r in rows if r.absolute_snr is not None]
    c_snrs = [r.contrast_snr for r in rows if r.contrast_snr is not None]
    resid = [r.residual_delta_i for r in rows if r.residual_delta_i is not None]
    pm, ps = _mean_std([float(v) for v in peaks])
    im, is_ = _mean_std([float(v) for v in ints])
    am, as_ = _mean_std([float(v) for v in abs_snrs])
    cm, cs = _mean_std([float(v) for v in c_snrs])
    rm, rs = _mean_std([float(v) for v in resid])
    return {
        "n": len(rows),
        "peak_nm_mean": pm,
        "peak_nm_std": ps,
        "intensity_mean": im,
        "intensity_std": is_,
        "intensity_cv_pct": _cv_pct(im, is_),
        "absolute_snr_mean": am,
        "absolute_snr_std": as_,
        "contrast_snr_mean": cm,
        "contrast_snr_std": cs,
        "contrast_snr_cv_pct": _cv_pct(cm, cs),
        "residual_delta_i_mean": rm,
        "residual_delta_i_std": rs,
    }


def write_figures(
    all_runs: dict[str, list[RunMetrics]],
    out_dir: Path,
) -> list[Path]:
    import matplotlib.pyplot as plt

    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    order = ["baseline", "cuvA", "cuvB"]
    shorts = [SERIES[k]["short"] for k in order]
    colors = [SERIES[k]["color"] for k in order]

    # 1) Reseat peak wavelength strip
    fig, ax = plt.subplots(figsize=(7.5, 4.2), layout="constrained")
    for i, key in enumerate(order):
        vals = [
            r.peak_nm
            for r in _kind_rows(all_runs[key], "reseat")
            if r.peak_nm is not None
        ]
        xs = [i + 1 + (j - (len(vals) - 1) / 2) * 0.06 for j in range(len(vals))]
        ax.scatter(xs, vals, color=colors[i], s=48, zorder=3, label=shorts[i])
        if vals:
            m, s = _mean_std([float(v) for v in vals])
            assert m is not None and s is not None
            ax.hlines(m, i + 0.7, i + 1.3, colors=colors[i], linewidths=2)
            ax.vlines(i + 1, m - s, m + s, colors=colors[i], linewidths=2)
    ax.axhline(GUIDE_NM, color="#94a3b8", linestyle="--", linewidth=1, label="guide 397 nm")
    ax.set_xticks([1, 2, 3], shorts)
    ax.set_ylabel("Annotated peak (nm)")
    ax.set_title("Reseat peak wavelength (mean ± σ)")
    ax.grid(True, axis="y", alpha=0.3)
    ax.legend(loc="best", fontsize=8)
    path = out_dir / "peak-wavelength-reseat.png"
    fig.savefig(path, dpi=140)
    plt.close(fig)
    written.append(path)

    # 2) Contrast SNR by kind (mean ± σ grouped bars)
    fig, ax = plt.subplots(figsize=(8.0, 4.5), layout="constrained")
    kinds = ["technical", "reseat"]
    width = 0.24
    x0 = list(range(len(kinds)))
    for i, key in enumerate(order):
        means = []
        stds = []
        for kind in kinds:
            block = stats_block(_kind_rows(all_runs[key], kind))
            means.append(block["contrast_snr_mean"] or 0.0)
            stds.append(block["contrast_snr_std"] or 0.0)
        xs = [x + (i - 1) * width for x in x0]
        ax.bar(
            xs,
            means,
            width=width,
            yerr=stds,
            color=colors[i],
            label=shorts[i],
            capsize=3,
            ecolor="#334155",
        )
    ax.set_xticks(x0, kinds)
    ax.set_ylabel("Continuum-contrast SNR")
    ax.set_title("Contrast SNR by replicate kind (mean ± σ)")
    ax.grid(True, axis="y", alpha=0.3)
    ax.legend(loc="best")
    path = out_dir / "contrast-snr-by-kind.png"
    fig.savefig(path, dpi=140)
    plt.close(fig)
    written.append(path)

    # 3) Technical residual overlays (3 panels)
    fig, axes = plt.subplots(1, 3, figsize=(11.5, 3.8), sharey=True, layout="constrained")
    for ax, key in zip(axes, order):
        series_dir = SERIES[key]["dir"]
        for run in _kind_rows(all_runs[key], "technical"):
            csv_path = series_dir / f"{run.file_stem}.csv"
            wl, corr = _load_corrected_csv(csv_path)
            wing = compute_wing_continuum_residual(
                wl,
                corr,
                left_wing=(380.0, 386.0),
                right_wing=(410.0, 420.0),
                peak_search=(GUIDE_NM, HALF_WINDOW),
            )
            ax.plot(wing.wavelength_nm, wing.residual, color=colors[order.index(key)], alpha=0.55, linewidth=1.2)
        ax.axvline(GUIDE_NM, color="#94a3b8", linestyle="--", linewidth=1)
        ax.axhline(0.0, color="#cbd5e1", linewidth=0.8)
        ax.set_xlim(380, 420)
        ax.set_title(SERIES[key]["short"])
        ax.set_xlabel("Em (nm)")
        ax.grid(True, alpha=0.25)
    axes[0].set_ylabel("Continuum residual (counts)")
    fig.suptitle("Technical replicates — wing-continuum residual", fontsize=11)
    path = out_dir / "overlay-technical-residuals.png"
    fig.savefig(path, dpi=140)
    plt.close(fig)
    written.append(path)

    # 4) Absolute vs contrast SNR scatter
    fig, ax = plt.subplots(figsize=(7.2, 4.8), layout="constrained")
    for key in order:
        xs = []
        ys = []
        for r in all_runs[key]:
            if r.absolute_snr is None or r.contrast_snr is None:
                continue
            if r.replicate_kind not in ("technical", "reseat", "sanity"):
                continue
            xs.append(r.absolute_snr)
            ys.append(r.contrast_snr)
        ax.scatter(xs, ys, color=SERIES[key]["color"], s=42, alpha=0.85, label=SERIES[key]["short"])
    ax.set_xlabel("Absolute-peak SNR (runner)")
    ax.set_ylabel("Continuum-contrast SNR")
    ax.set_title("Absolute SNR vs continuum-contrast SNR")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="best")
    path = out_dir / "abs-vs-contrast-snr.png"
    fig.savefig(path, dpi=140)
    plt.close(fig)
    written.append(path)

    return written


def build_summary(all_runs: dict[str, list[RunMetrics]]) -> dict[str, Any]:
    out: dict[str, Any] = {"guide_nm": GUIDE_NM, "series": {}}
    for key, rows in all_runs.items():
        by_kind = {
            kind: {
                **stats_block(_kind_rows(rows, kind)),
                "runs": [asdict(r) for r in _kind_rows(rows, kind)],
            }
            for kind in ("sanity", "technical", "reseat")
        }
        out["series"][key] = {
            "label": SERIES[key]["label"],
            "by_replicate_kind": by_kind,
        }
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=REPO_ROOT / "docs/assessment/figures/water-raman-20261203",
    )
    parser.add_argument(
        "--summary-json",
        type=Path,
        default=None,
        help="Optional path to write aggregate metrics JSON",
    )
    args = parser.parse_args(argv)

    all_runs: dict[str, list[RunMetrics]] = {}
    for key, meta in SERIES.items():
        series_dir = Path(meta["dir"])
        if not series_dir.is_dir():
            print(f"missing series dir: {series_dir}", file=sys.stderr)
            return 2
        all_runs[key] = collect_runs(key, series_dir)

    written = write_figures(all_runs, args.out_dir)
    summary = build_summary(all_runs)
    summary_path = args.summary_json or (args.out_dir / "campaign-compare-summary.json")
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    for path in written:
        print(path)
    print(f"summary={summary_path}")

    # Compact stdout table for the assessment author
    for key in ("baseline", "cuvA", "cuvB"):
        print(f"\n== {SERIES[key]['short']} ==")
        for kind in ("technical", "reseat"):
            b = stats_block(_kind_rows(all_runs[key], kind))
            print(
                f"  {kind}: n={b['n']} "
                f"peak={b['peak_nm_mean']}+/-{b['peak_nm_std']} "
                f"intCV%={None if b['intensity_cv_pct'] is None else round(b['intensity_cv_pct'], 1)} "
                f"absSNR={b['absolute_snr_mean']}+/-{b['absolute_snr_std']} "
                f"contrastSNR={b['contrast_snr_mean']}+/-{b['contrast_snr_std']} "
                f"contrastCV%={None if b['contrast_snr_cv_pct'] is None else round(b['contrast_snr_cv_pct'], 1)}"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
