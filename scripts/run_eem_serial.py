#!/usr/bin/env python3
"""Nested Em scans over an Ex grid → water-Raman EEM (blank or sample phase)."""

from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from ls55.freepath import run_freepath
from ls55.plot_spectrum import (
    load_freepath_csv,
    subtract_blank,
    write_corrected_csv,
    write_freepath_csv,
)
from ls55.sidecar import finalize_experiment_sidecar
from ls55.transactions import TransactionEngine
from ls55.transport import FakeTransport, LoggingTransport, SerialTransport

DEFAULT_EX_LO = 330.0
DEFAULT_EX_HI = 370.0
DEFAULT_EX_STEP = 5.0
DEFAULT_EM_LO = 360.0
DEFAULT_EM_HI = 440.0
DEFAULT_SLIT = 2.5
DEFAULT_INTERVAL = 1.0
DEFAULT_SPEED = 60


def _ex_grid(ex_lo: float, ex_hi: float, ex_step: float) -> list[float]:
    if ex_step <= 0:
        raise ValueError("ex_step must be > 0")
    if ex_hi < ex_lo:
        raise ValueError("ex_hi must be >= ex_lo")
    out: list[float] = []
    x = ex_lo
    # Inclusive end within 0.05 nm tolerance
    while x <= ex_hi + 1e-9:
        out.append(round(x, 1))
        x += ex_step
    return out


def _parse_ex_list(raw: str | None, ex_lo: float, ex_hi: float, ex_step: float) -> list[float]:
    if raw is None or not raw.strip():
        return _ex_grid(ex_lo, ex_hi, ex_step)
    vals: list[float] = []
    for part in raw.split(","):
        part = part.strip()
        if not part:
            continue
        vals.append(round(float(part), 1))
    if not vals:
        raise ValueError("--ex-list produced no wavelengths")
    return vals


def _blank_stem(ex_nm: float) -> str:
    return f"blank-ex{ex_nm:05.1f}".replace(".", "p")


def _sample_stem(ex_nm: float) -> str:
    return f"sample-ex{ex_nm:05.1f}".replace(".", "p")


def _align_dark_on(dark_wl, dark_i, on_wl, on_i):
    on_map = {round(w, 1): v for w, v in zip(on_wl, on_i)}
    wl, d, o = [], [], []
    for w, v in zip(dark_wl, dark_i):
        key = round(w, 1)
        if key in on_map:
            wl.append(key)
            d.append(v)
            o.append(on_map[key])
    return wl, d, o


def _write_matrix_csv(
    path: Path,
    rows: list[tuple[float, float, float, float, float]],
) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["ex_nm", "em_nm", "sample_on", "blank", "corrected"])
        for row in rows:
            writer.writerow(row)
    return path


def _ex_from_sample_stem(path: Path) -> float | None:
    # sample-ex350p0.csv → 350.0
    name = path.stem
    if not name.startswith("sample-ex"):
        return None
    raw = name[len("sample-ex") :].replace("p", ".")
    try:
        return float(raw)
    except ValueError:
        return None


def rebuild_matrix_from_sample_dir(sample_dir: Path, matrix_path: Path) -> int:
    """Stack all sample-ex*.csv under ``sample_dir`` into ``matrix_path``. Returns row count."""
    rows: list[tuple[float, float, float, float, float]] = []
    files = sorted(sample_dir.glob("sample-ex*.csv"))
    for csv_path in files:
        ex_nm = _ex_from_sample_stem(csv_path)
        if ex_nm is None:
            continue
        with csv_path.open(newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            for row in reader:
                rows.append(
                    (
                        ex_nm,
                        float(row["wavelength_nm"]),
                        float(row["sample_on"]),
                        float(row["blank"]),
                        float(row["corrected"]),
                    )
                )
    _write_matrix_csv(matrix_path, rows)
    return len(rows)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "LS 55 water-Raman EEM: nested Em scans over an Ex grid. "
            "Blank phase stores empty-seated-cuvette freepath CSVs; sample phase "
            "subtracts the matching blank grid and writes matrix.csv. "
            "Always ends source OFF after each Em line."
        )
    )
    src = parser.add_mutually_exclusive_group(required=False)
    src.add_argument("--port", help="Serial device path")
    src.add_argument("--fixture-dir", type=Path, help="Offline fixture directory")
    parser.add_argument(
        "--rebuild-matrix",
        action="store_true",
        help="Offline: stack sample/sample-ex*.csv into matrix.csv (no instrument)",
    )
    parser.add_argument(
        "--phase",
        choices=("blank", "sample"),
        required=False,
        help="blank = empty seated cuvette; sample = filled + blank-subtract",
    )
    parser.add_argument(
        "--stage2-pass",
        action="store_true",
        help="Operator sign-off that Stage 2 / Gate C passed",
    )
    parser.add_argument(
        "--compartment-closed",
        action="store_true",
        help="Required for --phase blank (empty seated cuvette, door shut)",
    )
    parser.add_argument(
        "--sample-loaded",
        action="store_true",
        help="Required for --phase sample (filled cuvette, door shut)",
    )
    parser.add_argument(
        "--series-id",
        default=None,
        help="Series id (default: wall-clock stamp). Shared across blank+sample.",
    )
    parser.add_argument(
        "--cuvette",
        default="B",
        help="Cuvette label recorded in sidecar (default B)",
    )
    parser.add_argument(
        "--log-dir",
        type=Path,
        default=REPO_ROOT / "logs" / "eem",
        help="Parent log dir; series lands in <log-dir>/<series-id>/",
    )
    parser.add_argument(
        "--blank-dir",
        type=Path,
        default=None,
        help="Blank CSV dir for sample phase (default: <series>/blank)",
    )
    parser.add_argument("--baud", type=int, default=9600)
    parser.add_argument("--timeout", type=float, default=30.0)
    parser.add_argument("--motion-timeout", type=float, default=60.0)
    parser.add_argument("--scan-timeout", type=float, default=300.0)
    parser.add_argument("--ex-lo", type=float, default=DEFAULT_EX_LO)
    parser.add_argument("--ex-hi", type=float, default=DEFAULT_EX_HI)
    parser.add_argument("--ex-step", type=float, default=DEFAULT_EX_STEP)
    parser.add_argument(
        "--ex-list",
        default=None,
        help="Comma-separated Ex list override (e.g. 350 for scout)",
    )
    parser.add_argument("--em-lo", type=float, default=DEFAULT_EM_LO)
    parser.add_argument("--em-hi", type=float, default=DEFAULT_EM_HI)
    parser.add_argument("--interval", type=float, default=DEFAULT_INTERVAL)
    parser.add_argument("--speed", type=int, default=DEFAULT_SPEED)
    parser.add_argument("--slit", type=float, default=DEFAULT_SLIT)
    args = parser.parse_args(argv)

    series_id = args.series_id or time.strftime("%Y%m%d-%H%M%S")
    series_dir = args.log_dir / series_id
    blank_dir = args.blank_dir or (series_dir / "blank")
    sample_dir = series_dir / "sample"

    if args.rebuild_matrix:
        if not args.series_id:
            print("Refusing: --rebuild-matrix requires --series-id", file=sys.stderr)
            return 2
        matrix_path = series_dir / "matrix.csv"
        n = rebuild_matrix_from_sample_dir(sample_dir, matrix_path)
        print(f"matrix_csv={matrix_path}", file=sys.stderr)
        print(f"rows={n}", file=sys.stderr)
        if n <= 0:
            print("FAIL: no sample-ex*.csv rows", file=sys.stderr)
            return 1
        print("PASS", file=sys.stderr)
        return 0

    if args.phase is None:
        print("Refusing: --phase blank|sample required (unless --rebuild-matrix)", file=sys.stderr)
        return 2
    if args.port is None and args.fixture_dir is None:
        print("Refusing: pass --port or --fixture-dir", file=sys.stderr)
        return 2
    if not args.stage2_pass:
        print("Refusing: pass --stage2-pass after Stage 2 PASS.", file=sys.stderr)
        return 2
    if args.phase == "blank" and not args.compartment_closed:
        print(
            "Refusing: pass --compartment-closed for blank (empty seated, door shut).",
            file=sys.stderr,
        )
        return 2
    if args.phase == "sample" and not args.sample_loaded:
        print(
            "Refusing: pass --sample-loaded for sample (filled cuvette, door shut).",
            file=sys.stderr,
        )
        return 2

    try:
        ex_values = _parse_ex_list(args.ex_list, args.ex_lo, args.ex_hi, args.ex_step)
    except ValueError as exc:
        print(f"Refusing: {exc}", file=sys.stderr)
        return 2

    phase_dir = blank_dir if args.phase == "blank" else sample_dir
    phase_dir.mkdir(parents=True, exist_ok=True)

    if args.phase == "sample":
        missing = [
            ex for ex in ex_values if not (blank_dir / f"{_blank_stem(ex)}.csv").is_file()
        ]
        if missing:
            print(
                f"Refusing: blank CSVs missing in {blank_dir} for Ex={missing}",
                file=sys.stderr,
            )
            return 2

    stamp = time.strftime("%Y%m%d-%H%M%S")
    raw_log = phase_dir / f"eem-{args.phase}-{stamp}.log"
    summary_path = series_dir / f"eem-{args.phase}-{stamp}.json"

    if args.fixture_dir is not None:
        inner = FakeTransport.from_fixture_dir(args.fixture_dir)
    else:
        inner = SerialTransport(args.port, baudrate=args.baud, timeout=0.05)

    transport = LoggingTransport(inner, raw_log)
    line_results: list[dict] = []
    matrix_rows: list[tuple[float, float, float, float, float]] = []
    all_passed = True
    warnings: list[str] = []
    errors: list[str] = []

    try:
        engine = TransactionEngine(transport, timeout_s=args.timeout, prompted=True)
        for i, ex_nm in enumerate(ex_values):
            print(
                f"[{args.phase}] Ex {ex_nm:g} nm ({i + 1}/{len(ex_values)})",
                file=sys.stderr,
            )
            result = run_freepath(
                engine,
                stage2_pass=True,
                compartment_closed=True,
                ex_nm=ex_nm,
                em_lo=args.em_lo,
                em_hi=args.em_hi,
                interval_nm=args.interval,
                speed=args.speed,
                slit_nm=args.slit,
                motion_timeout_s=args.motion_timeout,
                scan_timeout_s=args.scan_timeout,
            )
            line_summary: dict = {
                "ex_nm": ex_nm,
                "passed": result.passed,
                "errors": list(result.errors),
                "warnings": list(result.warnings),
            }
            if result.warnings:
                warnings.extend(f"Ex {ex_nm:g}: {w}" for w in result.warnings)
            if not result.passed:
                all_passed = False
                errors.extend(f"Ex {ex_nm:g}: {e}" for e in result.errors)
                line_results.append(line_summary)
                # Stop on first hard fail so remaining Ex lines are not burned.
                break

            if (
                result.dark is None
                or result.empty_on is None
                or not result.dark.intensity
                or not result.empty_on.intensity
            ):
                all_passed = False
                msg = f"Ex {ex_nm:g}: missing dark/ON spectrum"
                errors.append(msg)
                line_summary["errors"].append(msg)
                line_results.append(line_summary)
                break

            wl, dark, on = _align_dark_on(
                result.dark.wavelength_nm,
                result.dark.intensity,
                result.empty_on.wavelength_nm,
                result.empty_on.intensity,
            )
            if not wl:
                all_passed = False
                msg = f"Ex {ex_nm:g}: no aligned dark/ON wavelengths"
                errors.append(msg)
                line_summary["errors"].append(msg)
                line_results.append(line_summary)
                break

            if args.phase == "blank":
                csv_path = blank_dir / f"{_blank_stem(ex_nm)}.csv"
                write_freepath_csv(
                    csv_path, wavelength_nm=wl, dark=dark, empty_on=on
                )
                line_summary["csv"] = str(csv_path)
            else:
                blank_csv = blank_dir / f"{_blank_stem(ex_nm)}.csv"
                blank_wl, _, blank_on = load_freepath_csv(blank_csv)
                spectrum = subtract_blank(wl, on, blank_wl, blank_on)
                csv_path = sample_dir / f"{_sample_stem(ex_nm)}.csv"
                write_corrected_csv(
                    csv_path,
                    wavelength_nm=spectrum.wavelength_nm,
                    sample_on=spectrum.sample_on,
                    blank=spectrum.blank,
                    corrected=spectrum.corrected,
                )
                for em, s, b, c in zip(
                    spectrum.wavelength_nm,
                    spectrum.sample_on,
                    spectrum.blank,
                    spectrum.corrected,
                ):
                    matrix_rows.append((ex_nm, em, s, b, c))
                line_summary["csv"] = str(csv_path)
                line_summary["blank_csv"] = str(blank_csv)

            line_results.append(line_summary)
    finally:
        transport.close()

    matrix_path = None
    if args.phase == "sample" and matrix_rows:
        matrix_path = series_dir / "matrix.csv"
        _write_matrix_csv(matrix_path, matrix_rows)

    summary: dict = {
        "experiment": "eem",
        "phase": args.phase,
        "cuvette": args.cuvette,
        "series_id": series_id,
        "passed": all_passed and not errors,
        "baud": args.baud,
        "settings": {
            "ex_nm_list": ex_values,
            "em_lo": args.em_lo,
            "em_hi": args.em_hi,
            "interval_nm": args.interval,
            "speed": args.speed,
            "slit_nm": args.slit,
            "mx": 1,
        },
        "blank_dir": str(blank_dir),
        "sample_dir": str(sample_dir),
        "raw_log": str(raw_log),
        "matrix_csv": str(matrix_path) if matrix_path else None,
        "lines": line_results,
        "warnings": warnings,
        "errors": errors,
    }

    sidecar = finalize_experiment_sidecar(
        summary,
        repo_root=REPO_ROOT,
        geometry="right_angle_4w",
        method_name="eem",
        script_name="scripts/run_eem_serial.py",
    )
    # Preserve EEM-specific keys that §7 finalize does not map yet.
    for key in (
        "phase",
        "cuvette",
        "blank_dir",
        "sample_dir",
        "matrix_csv",
        "lines",
    ):
        if key in summary and key not in sidecar:
            sidecar[key] = summary[key]
    arts = dict(sidecar.get("artifacts") or {})
    if matrix_path is not None:
        arts["matrix_csv"] = str(matrix_path)
    arts["blank_dir"] = str(blank_dir)
    arts["sample_dir"] = str(sample_dir)
    sidecar["artifacts"] = arts
    series_dir.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(sidecar, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(sidecar, indent=2))
    print(f"raw_log={raw_log}", file=sys.stderr)
    print(f"summary={summary_path}", file=sys.stderr)
    print(f"series_dir={series_dir}", file=sys.stderr)
    if matrix_path:
        print(f"matrix_csv={matrix_path}", file=sys.stderr)

    if summary["passed"]:
        print(
            "PASS" + (" with warnings" if warnings else ""),
            file=sys.stderr,
        )
        return 0
    print("FAIL", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
