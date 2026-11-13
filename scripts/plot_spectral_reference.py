#!/usr/bin/env python3
"""Wavelength and wavenumber reference charts for this LS 55.

The user's guide specifies operating windows and one sensitivity number. It does
not publish a source-irradiance table, so the spec trace is that bound: the
standard photomultiplier is specified through 650 nm and falls to zero beyond
it; the optional R928 extends the bound to 900 nm. Measured curves are the
published DIY baselines (blank-subtracted counts).

Regenerate::

    uv run python scripts/plot_spectral_reference.py
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import textwrap
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional, Sequence

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.axes import Axes

REPO_ROOT = Path(__file__).resolve().parents[1]


def _load_series_loader():
    """Import ``notebooks/_lib/catalog.py`` without the notebook package path."""
    path = REPO_ROOT / "notebooks" / "_lib" / "catalog.py"
    spec = importlib.util.spec_from_file_location("series_catalog", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.load_series


load_series = _load_series_loader()

# Chemistry-lab split used on these charts. CIE photopic vision is the wider
# 380–780 nm interval; 400 and 700 nm keep ultraviolet, visible, and infrared
# from overlapping.
UV_VIS_NM = 400.0
VIS_IR_NM = 700.0
PLOT_LO_NM = 180.0
PLOT_HI_NM = 1050.0

# Published LS 55 bounds (User's Guide; see docs/reference/instrument-specs.md).
EX_LO_NM, EX_HI_NM = 200.0, 800.0
S5_LO_NM, S5_HI_NM = 200.0, 650.0
R928_LO_NM, R928_HI_NM = 200.0, 900.0
RHODAMINE_LO_NM, RHODAMINE_HI_NM = 230.0, 630.0
# Manual emission cut-on filters. Firmware $FW position 5 is 530 nm.
FILTERS_NM = (290.0, 350.0, 390.0, 430.0, 515.0)
FIRMWARE_FILTER_530_NM = 530.0
SPEC_RAMAN_SNR = 500.0
SPEC_RAMAN_EX_NM = 350.0
SPEC_RAMAN_GUIDE_NM = 397.0

VISIBLE_BANDS: tuple[tuple[float, float, str], ...] = (
    (400.0, 450.0, "#c4b5e0"),
    (450.0, 495.0, "#b7d4f0"),
    (495.0, 570.0, "#bfe6c8"),
    (570.0, 590.0, "#f8e7a2"),
    (590.0, 620.0, "#f8d0a8"),
    (620.0, 700.0, "#f3b7b0"),
)
UV_COLOR = "#ddd4f0"
IR_COLOR = "#f6d2cc"

SERIES: tuple[dict[str, Any], ...] = (
    {
        "experiment": "water-raman",
        "series_id": "20261103-1629",
        "window": None,
        "kind": "technical",
        "label": "Water Raman",
        "color": "#08519c",
        "guide_nm": 397.0,
    },
    {
        "experiment": "tonic-water",
        "series_id": "20261103-194005",
        "window": None,
        "kind": "technical",
        "label": "Tonic water",
        "color": "#c48a00",
        "guide_nm": 450.0,
    },
    {
        "experiment": "vitamin-b",
        "series_id": "20261106-115225",
        "window": "b6",
        "kind": "technical",
        "label": "B6 window",
        "color": "#238b45",
        "guide_nm": 370.0,
    },
    {
        "experiment": "vitamin-b",
        "series_id": "20261106-115225",
        "window": "folate",
        "kind": "technical",
        "label": "Folate window",
        "color": "#d94801",
        "guide_nm": 450.0,
    },
    {
        "experiment": "vitamin-b",
        "series_id": "20261106-115225",
        "window": "visible",
        "kind": "sanity",
        "label": "Visible window",
        "color": "#6a51a3",
        "guide_nm": 600.0,
    },
)

GUIDES_NM: tuple[tuple[float, str], ...] = (
    (370.0, "B6 370"),
    (397.0, "Raman 397"),
    (450.0, "450"),
    (600.0, "600"),
)


def _reciprocal_cm(values: float | np.ndarray) -> np.ndarray:
    """1e7 / values, with 0 mapped to NaN so axis transforms stay quiet."""
    arr = np.asarray(values, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        out = 1.0e7 / arr
    return np.where(np.isfinite(out), out, np.nan)


def nm_to_wavenumber(nm: float | np.ndarray) -> np.ndarray:
    """Absolute wavenumber in cm^-1. Wavelength is in nanometres."""
    return _reciprocal_cm(nm)


def wavenumber_to_nm(wavenumber: float | np.ndarray) -> np.ndarray:
    return _reciprocal_cm(wavenumber)


def stokes_shift_cm(ex_nm: float, em_nm: float) -> float:
    """Stokes shift (cm^-1) from an excitation wavelength to an emission wavelength."""
    return float(nm_to_wavenumber(ex_nm) - nm_to_wavenumber(em_nm))


def s5_window(nm: float | np.ndarray) -> np.ndarray:
    """1 inside the standard photomultiplier specification, else 0.

    The user's guide says the modified S5 response falls to zero past 650 nm.
    The height is an operating bound, not a claim of flat irradiance.
    """
    wavelength = np.asarray(nm, dtype=float)
    return ((wavelength >= S5_LO_NM) & (wavelength <= S5_HI_NM)).astype(float)


def r928_window(nm: float | np.ndarray) -> np.ndarray:
    """1 inside the optional R928 specification (200–900 nm), else 0."""
    wavelength = np.asarray(nm, dtype=float)
    return ((wavelength >= R928_LO_NM) & (wavelength <= R928_HI_NM)).astype(float)


@dataclass
class MeasuredTrace:
    label: str
    color: str
    kind: str
    n: int
    ex_nm: float
    em_lo: float
    em_hi: float
    guide_nm: float
    wavelength_nm: np.ndarray
    counts: np.ndarray
    normalized: np.ndarray
    peak_nm: float
    peak_counts: float

    @property
    def peak_wavenumber(self) -> float:
        return float(nm_to_wavenumber(self.peak_nm))


def _pick_runs(spec: dict[str, Any], cache: dict[tuple[str, str], list[dict]]) -> list[dict]:
    key = (spec["experiment"], spec["series_id"])
    if key not in cache:
        cache[key] = load_series(spec["experiment"], spec["series_id"], repo=REPO_ROOT)
    runs = cache[key]
    window = spec["window"]
    if window is not None:
        runs = [run for run in runs if run.get("window") == window]
    kind = spec["kind"]
    picked = [
        run
        for run in runs
        if run.get("replicate_kind") == kind and not run.get("clipped")
    ]
    if not picked:
        raise RuntimeError(
            f"No unclipped {kind} runs for {spec['experiment']}/{spec['series_id']} "
            f"window={window}"
        )
    return picked


def _median_counts(runs: Sequence[dict]) -> tuple[np.ndarray, np.ndarray]:
    columns: list[pd.Series] = []
    for run in runs:
        spectrum = run["spectrum"]
        series = spectrum.set_index("wavelength_nm")["corrected"].astype(float)
        columns.append(series)
    frame = pd.concat(columns, axis=1).sort_index()
    wavelength = frame.index.to_numpy(dtype=float)
    counts = np.nanmedian(frame.to_numpy(dtype=float), axis=1)
    return wavelength, counts


def load_measured_traces(repo: Path | None = None) -> list[MeasuredTrace]:
    """Median blank-subtracted emission for each published baseline window."""
    del repo  # load_series resolves paths from this repo
    cache: dict[tuple[str, str], list[dict]] = {}
    traces: list[MeasuredTrace] = []
    for spec in SERIES:
        runs = _pick_runs(spec, cache)
        wavelength, counts = _median_counts(runs)
        if not np.any(np.isfinite(counts)):
            raise RuntimeError(f"{spec['label']}: median spectrum is empty")
        peak_index = int(np.nanargmax(counts))
        peak_counts = float(counts[peak_index])
        if peak_counts == 0.0:
            raise RuntimeError(f"{spec['label']}: peak counts are 0")
        settings = runs[0].get("settings") or {}
        traces.append(
            MeasuredTrace(
                label=spec["label"],
                color=spec["color"],
                kind=spec["kind"],
                n=len(runs),
                ex_nm=float(runs[0]["ex_nm"]),
                em_lo=float(settings.get("em_lo", wavelength.min())),
                em_hi=float(settings.get("em_hi", wavelength.max())),
                guide_nm=float(spec["guide_nm"]),
                wavelength_nm=wavelength,
                counts=counts,
                normalized=counts / peak_counts,
                peak_nm=float(wavelength[peak_index]),
                peak_counts=peak_counts,
            )
        )
    return traces


def load_raman_snr(repo: Path | None = None) -> tuple[float, float, int]:
    """Brochure-comparison SNR from the published water-Raman summary.

    Returns mean, sample standard deviation, and n for the technical-plus-reseat
    calibration block (the figure quoted in the assessment).
    """
    root = repo or REPO_ROOT
    path = (
        root
        / "data/published/water-raman/20261103-1629/20261103-1629-summary.json"
    )
    summary = json.loads(path.read_text(encoding="utf-8"))
    block = summary["calibration_technical_plus_reseat"]
    return float(block["snr_mean"]), float(block["snr_std"]), int(block["n"])


def _x_of_nm(nm: float | np.ndarray, linear: str) -> np.ndarray:
    wavelength = np.asarray(nm, dtype=float)
    if linear == "wavelength":
        return wavelength
    if linear == "wavenumber":
        return nm_to_wavenumber(wavelength)
    raise ValueError(f"unknown axis {linear!r}")


def _shade_regions(ax: Axes, linear: str) -> None:
    def span(lo_nm: float, hi_nm: float, color: str) -> None:
        left = float(_x_of_nm(lo_nm, linear))
        right = float(_x_of_nm(hi_nm, linear))
        ax.axvspan(min(left, right), max(left, right), color=color, zorder=0)

    span(PLOT_LO_NM, UV_VIS_NM, UV_COLOR)
    for lo_nm, hi_nm, color in VISIBLE_BANDS:
        span(lo_nm, hi_nm, color)
    span(VIS_IR_NM, PLOT_HI_NM, IR_COLOR)


def _bar(
    ax: Axes,
    y: float,
    lo_nm: float,
    hi_nm: float,
    linear: str,
    color: str,
    hatch: str | None = None,
) -> None:
    left = float(_x_of_nm(lo_nm, linear))
    right = float(_x_of_nm(hi_nm, linear))
    ax.barh(
        y,
        abs(right - left),
        left=min(left, right),
        height=0.62,
        color=color,
        edgecolor="white",
        linewidth=0.4,
        hatch=hatch,
        zorder=3,
    )


def _region_labels(ax: Axes, linear: str, y: float) -> None:
    bands = (
        (PLOT_LO_NM, UV_VIS_NM, "Ultraviolet"),
        (UV_VIS_NM, VIS_IR_NM, "Visible"),
        (VIS_IR_NM, PLOT_HI_NM, "Infrared (near-IR)"),
    )
    for lo_nm, hi_nm, text in bands:
        mid_nm = 0.5 * (lo_nm + hi_nm)
        # Place the label on the wavelength midpoint so it sits in the band
        # even when the axis is linear in wavenumber.
        ax.text(
            float(_x_of_nm(mid_nm, linear)),
            y,
            text,
            ha="center",
            va="center",
            fontsize=8,
            color="#222222",
            zorder=5,
            bbox={
                "boxstyle": "round,pad=0.15",
                "facecolor": "white",
                "edgecolor": "none",
                "alpha": 0.88,
            },
        )


def _apply_limits(ax: Axes, linear: str) -> None:
    if linear == "wavelength":
        ax.set_xlim(PLOT_LO_NM, PLOT_HI_NM)
        return
    # High wavenumber (ultraviolet) on the left, matching the wavelength chart.
    ax.set_xlim(
        float(nm_to_wavenumber(PLOT_LO_NM)),
        float(nm_to_wavenumber(PLOT_HI_NM)),
    )


def _secondary_axis(ax: Axes, linear: str) -> None:
    if linear == "wavelength":
        secondary = ax.secondary_xaxis(
            "top", functions=(nm_to_wavenumber, wavenumber_to_nm)
        )
        secondary.set_xlabel("wavenumber (cm$^{-1}$)")
        return
    secondary = ax.secondary_xaxis(
        "top", functions=(wavenumber_to_nm, nm_to_wavenumber)
    )
    secondary.set_xlabel("wavelength (nm)")
    # Default ticks pile up toward the infrared on a linear-wavenumber axis.
    secondary.set_xticks([200, 300, 400, 500, 600, 800, 1000])


def _guide_lines(ax: Axes, linear: str, y_text: float) -> None:
    for guide_nm, name in GUIDES_NM:
        x = float(_x_of_nm(guide_nm, linear))
        ax.axvline(x, color="#4a4a4a", ls=":", lw=0.7, zorder=1)
        ax.text(
            x,
            y_text,
            name,
            rotation=90,
            ha="right",
            va="bottom",
            fontsize=6.5,
            color="#333333",
            clip_on=False,
        )


def draw_reference(
    linear: str,
    traces: Sequence[MeasuredTrace],
    raman_snr: tuple[float, float, int],
) -> plt.Figure:
    """One chart, linear in wavelength or in wavenumber."""
    if linear not in {"wavelength", "wavenumber"}:
        raise ValueError(linear)

    snr_mean, snr_std, snr_n = raman_snr
    raman = next(trace for trace in traces if trace.label == "Water Raman")
    spec_marker_y = SPEC_RAMAN_SNR / snr_mean

    fig, (ax_cap, ax_shape, ax_counts, ax_note) = plt.subplots(
        4,
        1,
        figsize=(12.4, 12.4),
        height_ratios=(1.25, 1.05, 1.05, 0.62),
        layout="constrained",
    )
    ax_shape.sharex(ax_cap)
    ax_counts.sharex(ax_cap)
    fig.set_facecolor("white")

    _shade_regions(ax_cap, linear)
    # Capability rows, top to bottom.
    cap_rows: list[tuple[float, str]] = []
    y = 10.0
    span_rows = (
        (y, "Excitation monochromator", EX_LO_NM, EX_HI_NM, "#1d4e89", None),
        (y - 1, "Rhodamine $CX$ (230–630 nm)", RHODAMINE_LO_NM, RHODAMINE_HI_NM, "#0e7c66", None),
        (y - 2, "Emission, standard S5", S5_LO_NM, S5_HI_NM, "#b86e00", None),
        (y - 3, "Emission, optional R928", R928_LO_NM, R928_HI_NM, "#6a3d9a", "//"),
    )
    for row_y, label, lo_nm, hi_nm, color, hatch in span_rows:
        _bar(ax_cap, row_y, lo_nm, hi_nm, linear, color, hatch)
        cap_rows.append((row_y, label))

    filter_y = y - 4
    cap_rows.append((filter_y, "Emission cut-on filters"))
    filter_x = _x_of_nm(np.asarray(FILTERS_NM), linear)
    ax_cap.scatter(
        filter_x,
        np.full(len(FILTERS_NM), filter_y),
        marker="|",
        s=140,
        c="#222222",
        linewidths=1.4,
        zorder=4,
        label="Manual cut-on",
    )
    ax_cap.scatter(
        [float(_x_of_nm(FIRMWARE_FILTER_530_NM, linear))],
        [filter_y],
        marker="x",
        s=36,
        c="#222222",
        zorder=4,
    )
    ax_cap.text(
        float(_x_of_nm(1030.0, linear)),
        filter_y,
        "× = 530 nm firmware",
        ha="right",
        va="center",
        fontsize=6.5,
        color="#333333",
        zorder=5,
    )

    for index, trace in enumerate(traces):
        row_y = 4.0 - index
        _bar(ax_cap, row_y, trace.em_lo, trace.em_hi, linear, trace.color)
        ax_cap.plot(
            float(_x_of_nm(trace.ex_nm, linear)),
            row_y,
            marker="v",
            color="black",
            markersize=5,
            zorder=5,
        )
        cap_rows.append(
            (
                row_y,
                f"{trace.label}  Em {trace.em_lo:.0f}–{trace.em_hi:.0f} nm",
            )
        )

    _region_labels(ax_cap, linear, 11.45)
    ax_cap.set_ylim(-0.7, 12.25)
    ax_cap.set_yticks([row[0] for row in cap_rows])
    ax_cap.set_yticklabels([row[1] for row in cap_rows])
    ax_cap.tick_params(axis="y", length=0)
    ax_cap.grid(True, axis="x", alpha=0.28, zorder=0)
    ax_cap.set_axisbelow(True)
    for spine in ("top", "right"):
        ax_cap.spines[spine].set_visible(False)
    _apply_limits(ax_cap, linear)
    _secondary_axis(ax_cap, linear)

    if linear == "wavelength":
        title = "LS 55 wavelength reference  ·  linear in wavelength"
        ax_counts.set_xlabel("wavelength (nm)")
    else:
        title = "LS 55 wavenumber reference  ·  linear in wavenumber, ultraviolet at left"
        ax_counts.set_xlabel("wavenumber (cm$^{-1}$)")
    ax_cap.set_title(title, loc="left", fontsize=12, pad=8)

    # Shape panel: each measured curve / its own maximum, plus the spec bound.
    _shade_regions(ax_shape, linear)
    shape_grid = np.linspace(PLOT_LO_NM, PLOT_HI_NM, 900)
    ax_shape.plot(
        _x_of_nm(shape_grid, linear),
        s5_window(shape_grid),
        color="#8a5a00",
        lw=1.8,
        zorder=2,
        label="S5 bound (0 past 650 nm)",
    )
    r928 = r928_window(shape_grid)
    # Draw only the extension past the standard tube so the two bounds stay distinct.
    r928_x = _x_of_nm(shape_grid, linear)
    past_s5 = shape_grid >= S5_HI_NM
    ax_shape.plot(
        r928_x[past_s5],
        r928[past_s5],
        color="#6a3d9a",
        lw=1.8,
        ls="--",
        zorder=2,
        label="R928 bound (to 900 nm)",
    )
    for trace in traces:
        kind = "technical" if trace.kind == "technical" else "sanity only"
        ax_shape.plot(
            _x_of_nm(trace.wavelength_nm, linear),
            trace.normalized,
            color=trace.color,
            lw=1.7,
            zorder=3,
            label=f"{trace.label} ({kind}, n={trace.n})",
        )
        ax_shape.plot(
            float(_x_of_nm(trace.peak_nm, linear)),
            1.0,
            marker="o",
            color=trace.color,
            markersize=4.5,
            zorder=4,
        )
    _guide_lines(ax_shape, linear, 0.02)
    ax_shape.axhline(0.0, color="#888888", lw=0.6, zorder=1)
    ax_shape.set_ylabel("intensity / own peak")
    ax_shape.set_ylim(-0.35, 1.45)
    ax_shape.grid(True, alpha=0.28, zorder=0)
    ax_shape.legend(loc="lower left", fontsize=6.4, framealpha=0.94)
    ax_shape.set_title(
        "Normalized shape  ·  spec window vs measured emission",
        loc="left",
        fontsize=10,
    )

    # Counts panel: one scale, referenced to the measured Raman peak.
    _shade_regions(ax_counts, linear)
    scale = raman.peak_counts
    for trace in traces:
        ax_counts.plot(
            _x_of_nm(trace.wavelength_nm, linear),
            trace.counts / scale,
            color=trace.color,
            lw=1.7,
            zorder=3,
        )
    # Level markers stay in the ultraviolet, clear of the measured bands.
    # A line across the whole axis would look like a predicted spectrum.
    y_max = max(spec_marker_y, max(float(np.nanmax(t.counts / scale)) for t in traces))
    ax_counts.set_ylim(-0.4, y_max * 1.22)
    tick_lo = float(_x_of_nm(210.0, linear))
    tick_hi = float(_x_of_nm(280.0, linear))
    ax_counts.plot(
        [tick_lo, tick_hi],
        [spec_marker_y, spec_marker_y],
        color="#8a5a00",
        lw=1.6,
        zorder=4,
    )
    ax_counts.plot(
        [tick_lo, tick_hi],
        [1.0, 1.0],
        color="#08519c",
        lw=1.3,
        ls="--",
        zorder=4,
    )
    ax_counts.text(
        float(_x_of_nm(195.0, linear)),
        y_max * 1.16,
        (
            f"brown tick: spec {SPEC_RAMAN_SNR:.0f}:1 at 397 nm\n"
            f"  = {spec_marker_y:.1f}× this Raman peak\n"
            "  if the noise matched\n"
            "blue tick: measured Raman peak"
        ),
        va="top",
        ha="left",
        fontsize=6.5,
        color="#333333",
    )
    ax_counts.axhline(0.0, color="#888888", lw=0.6, zorder=1)
    ax_counts.set_ylabel("counts / measured Raman peak")
    ax_counts.grid(True, alpha=0.28, zorder=0)
    ax_counts.set_title(
        "Measured intensity on the water-Raman scale  ·  brochure SNR is one wavelength, not a spectrum",
        loc="left",
        fontsize=10,
    )

    stokes_guide = stokes_shift_cm(SPEC_RAMAN_EX_NM, SPEC_RAMAN_GUIDE_NM)
    stokes_measured = stokes_shift_cm(raman.ex_nm, raman.peak_nm)
    peak_bits = []
    for trace in traces:
        at_edge = bool(
            np.isclose(trace.peak_nm, trace.wavelength_nm[0])
            or np.isclose(trace.peak_nm, trace.wavelength_nm[-1])
        )
        kind = "edge max" if at_edge else "median peak"
        peak_bits.append(
            f"{trace.label} {kind} {trace.peak_nm:.1f} nm "
            f"({trace.peak_wavenumber:.0f} cm$^{{-1}}$, {trace.peak_counts:.0f} counts, "
            f"Ex {trace.ex_nm:.0f} nm)"
        )
    note = (
        f"LS 55 firmware F1, SN 79787. Bands: ultraviolet < {UV_VIS_NM:.0f} nm, "
        f"visible {UV_VIS_NM:.0f}–{VIS_IR_NM:.0f} nm, infrared > {VIS_IR_NM:.0f} nm "
        "(near-IR on this scale; mid-IR is far past 900 nm). "
        "Triangles mark excitation. Filter ticks are the manual cut-ons at "
        "290, 350, 390, 430, and 515 nm. "
        "The user's guide does not tabulate lamp irradiance versus wavelength. "
        "The brown step is the published detector bound, not a predicted spectrum: "
        "the standard S5 tube is specified through 650 nm and falls to zero beyond it; "
        "the optional R928 extends that bound to 900 nm and is not confirmed on this unit. "
        "Rhodamine correction absorbs 230–630 nm. No excitation scan has been recorded. "
        "Middle panel: each curve is its own maximum. "
        "Lower panel: counts divided by the measured water-Raman median peak. "
        f"Brochure water-Raman SNR is {SPEC_RAMAN_SNR:.0f}:1 at Ex {SPEC_RAMAN_EX_NM:.0f} nm, "
        f"10 nm slits; this fixture is {snr_mean:.0f} ± {snr_std:.0f} (n={snr_n}, technical + reseat). "
        f"O–H Stokes shift from {SPEC_RAMAN_EX_NM:.0f} nm: guide {SPEC_RAMAN_GUIDE_NM:.0f} nm "
        f"= {stokes_guide:.0f} cm$^{{-1}}$; median peak {raman.peak_nm:.1f} nm "
        f"= {stokes_measured:.0f} cm$^{{-1}}$. "
        + " ".join(peak_bits)
        + ". Curves are blank-subtracted medians of the unclipped published runs, "
        "with no grating or PMT correction. Slits and scan speed differ across series. "
        "DIY square-bore holder, Gate D open — not a factory L2250140 claim."
    )
    ax_note.axis("off")
    ax_note.text(
        0.0,
        1.0,
        textwrap.fill(note, width=168),
        transform=ax_note.transAxes,
        ha="left",
        va="top",
        fontsize=6.6,
        color="#333333",
        linespacing=1.35,
    )
    return fig


def write_charts(
    out_dir: Path,
    traces: Optional[Sequence[MeasuredTrace]] = None,
    raman_snr: Optional[tuple[float, float, int]] = None,
) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    traces = list(traces) if traces is not None else load_measured_traces()
    raman_snr = raman_snr if raman_snr is not None else load_raman_snr()
    written: list[Path] = []
    for linear, name in (
        ("wavelength", "wavelength-reference.png"),
        ("wavenumber", "wavenumber-reference.png"),
    ):
        fig = draw_reference(linear, traces, raman_snr)
        path = out_dir / name
        fig.savefig(path, dpi=160)
        plt.close(fig)
        written.append(path)
    return written


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=REPO_ROOT / "docs/reference/figures",
        help="Directory for the PNG charts",
    )
    args = parser.parse_args(argv)
    plt.rcParams.update(
        {
            "axes.grid": False,
            "font.size": 9,
            "axes.labelsize": 10,
        }
    )
    paths = write_charts(args.out_dir)
    traces = load_measured_traces()
    snr_mean, snr_std, snr_n = load_raman_snr()
    print(f"Water Raman SNR {snr_mean:.1f} ± {snr_std:.1f} (n={snr_n}) vs spec {SPEC_RAMAN_SNR:.0f}:1")
    for trace in traces:
        print(
            f"{trace.label}: n={trace.n} {trace.kind}  "
            f"Ex {trace.ex_nm:.0f} nm  "
            f"peak {trace.peak_nm:.1f} nm ({trace.peak_wavenumber:.0f} cm^-1)  "
            f"{trace.peak_counts:.0f} counts"
        )
    for path in paths:
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
