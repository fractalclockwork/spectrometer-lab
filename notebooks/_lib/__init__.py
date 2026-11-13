"""Shared helpers for series exploration notebooks.

Notebooks should put ``notebooks/`` on ``sys.path`` then ``import _lib``.
"""

from _lib.catalog import (
    BRINGUP_FW,
    BRINGUP_SN,
    DEFAULT_GUIDES,
    VITAMIN_GUIDES_NM,
    find_repo,
    freepath_settings,
    git_short,
    load_logs_prefix,
    load_run,
    load_series,
    meta_dataframe,
    provenance_header,
    resolve_path,
    series_dir,
)
from _lib.peaks import (
    derivative_peak_nm,
    fit_gaussian,
    gaussian,
    hf_power,
    pca_svd,
    raman_shift_cm1,
    savgol_bundle,
    spatial_fft,
    stack_vectors,
    summarize_block,
    u_expanded,
)
from _lib.plotting import KIND_COLORS, apply_style, plot_overlays

__all__ = [
    "BRINGUP_FW",
    "BRINGUP_SN",
    "DEFAULT_GUIDES",
    "KIND_COLORS",
    "VITAMIN_GUIDES_NM",
    "apply_style",
    "derivative_peak_nm",
    "find_repo",
    "fit_gaussian",
    "freepath_settings",
    "gaussian",
    "git_short",
    "hf_power",
    "load_logs_prefix",
    "load_run",
    "load_series",
    "meta_dataframe",
    "pca_svd",
    "plot_overlays",
    "provenance_header",
    "raman_shift_cm1",
    "resolve_path",
    "savgol_bundle",
    "series_dir",
    "spatial_fft",
    "stack_vectors",
    "summarize_block",
    "u_expanded",
]
