#!/usr/bin/env python3
"""Vitamin B tablet emission survey with matched water-blank subtraction."""

from __future__ import annotations

import argparse
import json
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from ls55.freepath import run_freepath
from ls55.plot_spectrum import (
    annotate_guide_peaks,
    load_blank_intensity_csv,
    plot_annotated_emission,
    subtract_blank,
    write_corrected_csv,
)
from ls55.sidecar import finalize_experiment_sidecar
from ls55.transactions import TransactionEngine
from ls55.transport import FakeTransport, LoggingTransport, SerialTransport

CLIP_THRESHOLD = 900000.0
DEFAULT_HALF_WINDOW_NM = 15.0


@dataclass(frozen=True)
class WindowSpec:
    """Locked optics and annotation guides for one survey window."""

    feature: str
    ex_nm: float
    em_lo: float
    em_hi: float
    slit_nm: float
    speed: int
    guides: tuple[tuple[float, str], ...]
    half_window_nm: float = DEFAULT_HALF_WINDOW_NM

    @property
    def primary_guide_nm(self) -> float:
        return self.guides[0][0]


WINDOWS: dict[str, WindowSpec] = {
    "b6": WindowSpec(
        feature="pyridoxine emission",
        ex_nm=290.0,
        em_lo=340.0,
        em_hi=480.0,
        slit_nm=5.0,
        speed=120,
        guides=((370.0, "Pyridoxine ~370"),),
    ),
    "folate": WindowSpec(
        feature="folic acid emission",
        ex_nm=360.0,
        em_lo=390.0,
        em_hi=560.0,
        slit_nm=5.0,
        speed=120,
        guides=(
            (450.0, "Folate ~450"),
            (410.0, "Water Raman ~410"),
        ),
    ),
    "visible": WindowSpec(
        feature="B12 or red-dye emission",
        ex_nm=530.0,
        em_lo=560.0,
        em_hi=650.0,
        slit_nm=10.0,
        speed=60,
        guides=((600.0, "B12 / dye ~600"),),
    ),
}


def resolve_optics(
    window: str,
    *,
    ex: float | None = None,
    em_lo: float | None = None,
    em_hi: float | None = None,
    slit: float | None = None,
    speed: int | None = None,
    guide: float | None = None,
    half_window: float | None = None,
) -> dict[str, object]:
    """Fill missing optics from the locked window. ``guide`` replaces the guide list."""
    spec = WINDOWS[window]
    guides = spec.guides
    if guide is not None:
        guides = ((float(guide), f"Guide ~{float(guide):g}"),)
    return {
        "window": window,
        "feature": spec.feature,
        "ex_nm": spec.ex_nm if ex is None else float(ex),
        "em_lo": spec.em_lo if em_lo is None else float(em_lo),
        "em_hi": spec.em_hi if em_hi is None else float(em_hi),
        "slit_nm": spec.slit_nm if slit is None else float(slit),
        "speed": spec.speed if speed is None else int(speed),
        "guides": guides,
        "primary_guide_nm": guides[0][0],
        "half_window_nm": (
            spec.half_window_nm if half_window is None else float(half_window)
        ),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "LS 55 vitamin B usefulness survey: dark + sample ON, subtract a "
            "matched distilled-water blank, annotate the window guides. "
            "Always ends source OFF."
        )
    )
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--port", help="Serial device path")
    src.add_argument("--fixture-dir", type=Path, help="Offline fixture directory")
    parser.add_argument(
        "--window",
        required=True,
        choices=tuple(WINDOWS),
        help="Survey window: b6 (Ex 290), folate (Ex 360), or visible (Ex 530)",
    )
    parser.add_argument(
        "--stage2-pass",
        action="store_true",
        help="Operator sign-off that Stage 2 / Gate C passed",
    )
    parser.add_argument(
        "--sample-loaded",
        action="store_true",
        help="Quartz cuvette with vitamin B extract seated; door fully closed",
    )
    parser.add_argument(
        "--blank",
        type=Path,
        required=True,
        help=(
            "Matched distilled-water blank CSV for this window "
            "(same Ex/slits/speed/step/Em span)"
        ),
    )
    parser.add_argument(
        "--log-dir",
        type=Path,
        default=REPO_ROOT / "logs" / "vitamin-b",
    )
    parser.add_argument(
        "--extract",
        default="1 tab/100 mL",
        help="Tablet extract tag (default: 1 tab/100 mL)",
    )
    parser.add_argument(
        "--replicate-kind",
        choices=("sanity", "technical", "reseat"),
        default=None,
        help="Tag this acquisition for series aggregation",
    )
    parser.add_argument(
        "--series-id",
        default=None,
        help="Series identifier shared across usefulness-gate replicates",
    )
    parser.add_argument("--baud", type=int, default=9600)
    parser.add_argument("--timeout", type=float, default=30.0)
    parser.add_argument("--motion-timeout", type=float, default=60.0)
    parser.add_argument(
        "--scan-timeout",
        type=float,
        default=300.0,
        help="Per-arm scan timeout in seconds (visible window is the slow one)",
    )
    parser.add_argument("--ex", type=float, default=None)
    parser.add_argument("--em-lo", type=float, default=None)
    parser.add_argument("--em-hi", type=float, default=None)
    parser.add_argument("--interval", type=float, default=2.0)
    parser.add_argument("--speed", type=int, default=None)
    parser.add_argument("--slit", type=float, default=None)
    parser.add_argument(
        "--guide",
        type=float,
        default=None,
        help="Replace the window guide list with this single wavelength (nm)",
    )
    parser.add_argument(
        "--half-window",
        type=float,
        default=None,
        help="Local-max half-window around each guide (default 15 nm)",
    )
    args = parser.parse_args(argv)
    optics = resolve_optics(
        args.window,
        ex=args.ex,
        em_lo=args.em_lo,
        em_hi=args.em_hi,
        slit=args.slit,
        speed=args.speed,
        guide=args.guide,
        half_window=args.half_window,
    )
    guides: tuple[tuple[float, str], ...] = optics["guides"]  # type: ignore[assignment]
    primary = float(optics["primary_guide_nm"])
    half_window = float(optics["half_window_nm"])
    ex_nm = float(optics["ex_nm"])
    em_lo = float(optics["em_lo"])
    em_hi = float(optics["em_hi"])
    slit_nm = float(optics["slit_nm"])
    speed = int(optics["speed"])

    if not args.stage2_pass:
        print(
            "Refusing: pass --stage2-pass after Stage 2 PASS.",
            file=sys.stderr,
        )
        return 2
    if not args.sample_loaded:
        print(
            "Refusing: pass --sample-loaded (quartz + vitamin B extract, door shut).",
            file=sys.stderr,
        )
        return 2
    if not args.blank.is_file():
        print(f"Refusing: blank CSV not found: {args.blank}", file=sys.stderr)
        return 2

    args.log_dir.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    stem = f"vitamin-b-{args.window}-{stamp}"
    raw_log = args.log_dir / f"{stem}.log"
    summary_path = args.log_dir / f"{stem}.json"
    csv_path = args.log_dir / f"{stem}.csv"
    png_path = args.log_dir / f"{stem}.png"

    if args.fixture_dir is not None:
        inner = FakeTransport.from_fixture_dir(args.fixture_dir)
    else:
        inner = SerialTransport(args.port, baudrate=args.baud, timeout=0.05)

    transport = LoggingTransport(inner, raw_log)
    try:
        engine = TransactionEngine(transport, timeout_s=args.timeout, prompted=True)
        result = run_freepath(
            engine,
            stage2_pass=True,
            compartment_closed=True,
            ex_nm=ex_nm,
            em_lo=em_lo,
            em_hi=em_hi,
            interval_nm=args.interval,
            speed=speed,
            slit_nm=slit_nm,
            motion_timeout_s=args.motion_timeout,
            scan_timeout_s=args.scan_timeout,
        )
    finally:
        transport.close()

    clipped = False
    max_abs = None
    if result.empty_on is not None:
        max_abs = result.empty_on.max_abs_intensity
        clipped = bool(max_abs is not None and max_abs >= CLIP_THRESHOLD)
        if any("0107" in (w or "") for w in result.warnings):
            clipped = True

    summary = result.to_dict()
    summary["experiment"] = "vitamin-b"
    summary["window"] = args.window
    summary["sample"] = f"vitamin B tablet {args.extract}"
    summary["extract"] = args.extract
    summary["expected"] = {
        "feature": optics["feature"],
        "guide_nm": primary,
        "guides_nm": [nm for nm, _label in guides],
        "guide_labels": [label for _nm, label in guides],
        "ex_nm": ex_nm,
        "half_window_nm": half_window,
    }
    summary["baud"] = args.baud
    summary["blank_csv"] = str(args.blank)
    summary["replicate_kind"] = args.replicate_kind
    summary["series_id"] = args.series_id
    summary["clipped"] = clipped
    summary["max_abs_intensity"] = max_abs
    summary["raw_log"] = str(raw_log)
    summary["csv"] = None
    summary["png"] = None
    summary["peaks"] = []
    summary["peak"] = None
    summary["postprocess_errors"] = []

    if (
        result.passed
        and result.empty_on is not None
        and result.empty_on.intensity
    ):
        try:
            blank_wl, blank_i = load_blank_intensity_csv(args.blank)
            spectrum = subtract_blank(
                result.empty_on.wavelength_nm,
                result.empty_on.intensity,
                blank_wl,
                blank_i,
            )
            peaks = annotate_guide_peaks(
                spectrum.wavelength_nm,
                spectrum.corrected,
                guide_nm=tuple(nm for nm, _label in guides),
                guide_labels=tuple(label for _nm, label in guides),
                half_window_nm=half_window,
            )
            guide_peak = next(
                (p for p in peaks if p.guide_nm is not None and abs(p.guide_nm - primary) <= 0.5),
                None,
            )
            write_corrected_csv(
                csv_path,
                wavelength_nm=spectrum.wavelength_nm,
                sample_on=spectrum.sample_on,
                blank=spectrum.blank,
                corrected=spectrum.corrected,
            )
            peak_note = ""
            if guide_peak is not None:
                delta = guide_peak.observed_nm - primary
                peak_note = (
                    f"  peak={guide_peak.observed_nm:g} nm"
                    f"  Δ={delta:+.1f} nm"
                    f"  I={guide_peak.observed_intensity:.0f}"
                )
            plot_annotated_emission(
                png_path,
                wavelength_nm=spectrum.wavelength_nm,
                corrected=spectrum.corrected,
                peaks=peaks,
                title=(
                    f"Vitamin B {args.window} {args.extract} (blank-subtracted)"
                ),
                subtitle=(
                    f"ex={ex_nm:g} nm  slits={slit_nm:g} nm  "
                    f"Em {em_lo:g}–{em_hi:g} nm  SI={args.interval:g}"
                    f"{peak_note}"
                    + ("  CLIPPED" if clipped else "")
                ),
                blank_path=args.blank,
            )
            summary["csv"] = str(csv_path)
            summary["png"] = str(png_path)
            summary["peaks"] = [asdict(p) for p in peaks]
            if guide_peak is not None:
                summary["peak"] = {
                    "observed_nm": guide_peak.observed_nm,
                    "observed_intensity": guide_peak.observed_intensity,
                    "delta_nm": guide_peak.observed_nm - primary,
                    "guide_nm": primary,
                }
            if clipped:
                result.warnings.append(
                    f"intensity near clip ceiling "
                    f"(max |I|={max_abs}); dilute further before series"
                )
                summary["warnings"] = result.warnings
        except (OSError, ValueError) as exc:
            summary["postprocess_errors"].append(str(exc))
            result.errors.append(f"postprocess: {exc}")
            result.passed = False
            summary["passed"] = False
            if "errors" in summary:
                summary["errors"] = result.errors

    sidecar = finalize_experiment_sidecar(
        summary,
        repo_root=REPO_ROOT,
        geometry="right_angle_4w",
        method_name=f"vitamin-b-{args.window}",
        script_name="scripts/run_vitamin_b_serial.py",
    )
    summary_path.write_text(json.dumps(sidecar, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(sidecar, indent=2))
    print(f"raw_log={raw_log}", file=sys.stderr)
    print(f"summary={summary_path}", file=sys.stderr)
    if sidecar.get("csv"):
        print(f"csv={csv_path}", file=sys.stderr)
    if sidecar.get("png"):
        print(f"png={png_path}", file=sys.stderr)

    if result.passed and not summary["postprocess_errors"]:
        print(
            "PASS" + (" with warnings" if result.warnings else ""),
            file=sys.stderr,
        )
        return 0
    print("FAIL", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
