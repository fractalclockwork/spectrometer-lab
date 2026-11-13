"""Shared plot helpers for series notebooks."""

from __future__ import annotations

from typing import Any, Optional

import matplotlib.pyplot as plt

KIND_COLORS = {
    "sanity": "#1b9e77",
    "technical": "#d95f02",
    "reseat": "#7570b3",
    "other": "#666666",
}


def apply_style() -> None:
    plt.rcParams.update(
        {
            "figure.figsize": (9, 4.5),
            "axes.grid": True,
            "grid.alpha": 0.3,
            "axes.titlesize": 11,
            "axes.labelsize": 10,
        }
    )


def plot_overlays(
    runs: list[dict[str, Any]],
    title: str,
    guide_nm: Optional[float] = None,
    *,
    y_col: str = "corrected",
):
    fig, ax = plt.subplots()
    for r in runs:
        sp = r["spectrum"]
        kind = r["replicate_kind"]
        ax.plot(
            sp["wavelength_nm"],
            sp[y_col],
            color=KIND_COLORS.get(kind, "#333"),
            alpha=0.85,
            label=f"{r['stamp']} ({kind})",
        )
    if guide_nm is not None:
        ax.axvline(
            guide_nm,
            color="k",
            ls="--",
            lw=1,
            alpha=0.5,
            label=f"guide {guide_nm:g} nm",
        )
    ax.set_xlabel("wavelength (nm)")
    ax.set_ylabel(f"{y_col} intensity (counts)")
    ax.set_title(title)
    ax.legend(fontsize=7, ncol=2, loc="best")
    fig.tight_layout()
    return fig
