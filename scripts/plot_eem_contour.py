#!/usr/bin/env python3
"""Contour / heatmap of a blank-corrected water-Raman EEM matrix.csv."""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

RAMAN_SHIFT_CM = 3400.0
GUIDE_EX_NM = 350.0


def raman_em_nm(ex_nm: float, shift_cm: float = RAMAN_SHIFT_CM) -> float:
    """Stokes Em for a fixed Raman shift (λ in nm, shift in cm⁻¹)."""
    inv = (1.0 / float(ex_nm)) - (shift_cm / 1.0e7)
    if inv <= 0:
        raise ValueError(f"non-physical Stokes Em for Ex={ex_nm}")
    return 1.0 / inv


def load_matrix_csv(
    path: Path,
) -> tuple[list[float], list[float], list[list[float]]]:
    """
    Load ``ex_nm,em_nm,sample_on,blank,corrected`` into a dense grid.

    Returns ``(ex_axis, em_axis, Z)`` where ``Z[i_em][i_ex]`` is corrected
    intensity (NaN where missing).
    """
    path = Path(path)
    cells: dict[tuple[float, float], float] = {}
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        required = {"ex_nm", "em_nm", "corrected"}
        if reader.fieldnames is None or not required.issubset(reader.fieldnames):
            raise ValueError(
                f"{path}: expected columns including ex_nm,em_nm,corrected; "
                f"got {reader.fieldnames!r}"
            )
        for row in reader:
            ex = round(float(row["ex_nm"]), 1)
            em = round(float(row["em_nm"]), 1)
            cells[(ex, em)] = float(row["corrected"])
    if not cells:
        raise ValueError(f"{path}: no data rows")

    ex_axis = sorted({ex for ex, _ in cells})
    em_axis = sorted({em for _, em in cells})
    z: list[list[float]] = []
    for em in em_axis:
        row = []
        for ex in ex_axis:
            row.append(cells.get((ex, em), float("nan")))
        z.append(row)
    return ex_axis, em_axis, z


def plot_eem_contour(
    matrix_path: Path,
    out_path: Path,
    *,
    title: str | None = None,
    shift_cm: float = RAMAN_SHIFT_CM,
    slice_ex_nm: float | None = GUIDE_EX_NM,
) -> Path:
    """Write heatmap + locus overlays (+ optional Ex slice inset) to ``out_path``."""
    import matplotlib.pyplot as plt
    import numpy as np
    from matplotlib import colors

    ex_axis, em_axis, z = load_matrix_csv(matrix_path)
    Z = np.asarray(z, dtype=float)
    Ex, Em = np.meshgrid(ex_axis, em_axis)

    finite = Z[np.isfinite(Z)]
    if finite.size == 0:
        raise ValueError(f"{matrix_path}: all corrected values are non-finite")

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(
        1,
        2 if slice_ex_nm is not None else 1,
        figsize=(11.0 if slice_ex_nm is not None else 7.5, 5.0),
        layout="constrained",
    )
    if slice_ex_nm is None:
        ax = axes
        ax_slice = None
    else:
        ax, ax_slice = axes

    vmax = float(np.nanpercentile(np.abs(finite), 99))
    vmax = max(vmax, 1.0)
    norm = colors.TwoSlopeNorm(vmin=-vmax, vcenter=0.0, vmax=vmax)
    mesh = ax.pcolormesh(
        Ex,
        Em,
        Z,
        shading="nearest",
        cmap="coolwarm",
        norm=norm,
    )
    fig.colorbar(mesh, ax=ax, label="Corrected intensity (counts)")

    ex_lo, ex_hi = float(min(ex_axis)), float(max(ex_axis))
    em_lo, em_hi = float(min(em_axis)), float(max(em_axis))

    # Rayleigh Em = Ex (where it crosses the Em window)
    ray_ex = [x for x in ex_axis if em_lo <= x <= em_hi]
    if len(ray_ex) >= 2:
        ax.plot(ray_ex, ray_ex, "k--", linewidth=1.2, label="Rayleigh Em=Ex")
    elif len(ray_ex) == 1:
        ax.plot(ray_ex, ray_ex, "ko", markersize=4, label="Rayleigh Em=Ex")

    # Raman Stokes locus
    ram_ex: list[float] = []
    ram_em: list[float] = []
    for x in np.linspace(ex_lo, ex_hi, 80):
        try:
            y = raman_em_nm(float(x), shift_cm)
        except ValueError:
            continue
        if em_lo <= y <= em_hi:
            ram_ex.append(float(x))
            ram_em.append(float(y))
    if ram_ex:
        ax.plot(
            ram_ex,
            ram_em,
            color="#166534",
            linewidth=1.6,
            label=f"Raman Δν={shift_cm:g} cm⁻¹",
        )

    ax.set_xlabel("Excitation (nm)")
    ax.set_ylabel("Emission (nm)")
    ax.set_title(title or "Water Raman EEM (blank-corrected)")
    ax.set_xlim(ex_lo, ex_hi)
    ax.set_ylim(em_lo, em_hi)
    ax.legend(loc="upper left", fontsize=8)
    ax.grid(True, alpha=0.25)

    if ax_slice is not None and slice_ex_nm is not None:
        # Nearest Ex column
        ex_idx = min(range(len(ex_axis)), key=lambda i: abs(ex_axis[i] - slice_ex_nm))
        ex_used = ex_axis[ex_idx]
        y = [Z[i][ex_idx] for i in range(len(em_axis))]
        ax_slice.plot(em_axis, y, color="#1d4ed8", linewidth=1.5)
        try:
            guide = raman_em_nm(ex_used, shift_cm)
            ax_slice.axvline(
                guide,
                color="#166534",
                linestyle="--",
                linewidth=1.2,
                label=f"Stokes ~{guide:.0f} nm",
            )
        except ValueError:
            pass
        ax_slice.set_xlabel("Emission (nm)")
        ax_slice.set_ylabel("Corrected intensity")
        ax_slice.set_title(f"Ex = {ex_used:g} nm slice")
        ax_slice.legend(loc="best", fontsize=8)
        ax_slice.grid(True, alpha=0.3)

    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Plot blank-corrected EEM matrix.csv as contour/heatmap."
    )
    parser.add_argument(
        "--matrix",
        type=Path,
        required=True,
        help="Path to matrix.csv (ex_nm,em_nm,sample_on,blank,corrected)",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Output PNG (default: <matrix-dir>/eem-contour.png)",
    )
    parser.add_argument("--title", default=None)
    parser.add_argument(
        "--shift-cm",
        type=float,
        default=RAMAN_SHIFT_CM,
        help="Raman shift for locus overlay (cm⁻¹)",
    )
    parser.add_argument(
        "--slice-ex",
        type=float,
        default=GUIDE_EX_NM,
        help="Ex wavelength for side-panel slice (set <0 to disable)",
    )
    args = parser.parse_args(argv)

    if not args.matrix.is_file():
        print(f"Refusing: matrix not found: {args.matrix}", file=sys.stderr)
        return 2

    out = args.out or (args.matrix.parent / "eem-contour.png")
    slice_ex = None if args.slice_ex < 0 else args.slice_ex
    try:
        path = plot_eem_contour(
            args.matrix,
            out,
            title=args.title,
            shift_cm=args.shift_cm,
            slice_ex_nm=slice_ex,
        )
    except (OSError, ValueError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    print(f"png={path}", file=sys.stderr)
    print("PASS", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
