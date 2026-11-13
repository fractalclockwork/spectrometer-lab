"""Peak fitting and signal-processing helpers for series notebooks."""

from __future__ import annotations

from typing import Any, Optional

import numpy as np
import pandas as pd
from scipy.optimize import curve_fit
from scipy.signal import savgol_filter


def gaussian(x, amp, mu, sigma, baseline):
    return amp * np.exp(-0.5 * ((x - mu) / sigma) ** 2) + baseline


def raman_shift_cm1(ex_nm: float, em_nm: float) -> float:
    return 1e7 * (1.0 / float(ex_nm) - 1.0 / float(em_nm))


def fit_gaussian(
    wl: np.ndarray,
    y: np.ndarray,
    *,
    guide_nm: float,
    half_window_nm: float,
) -> dict[str, Any]:
    mask = np.abs(wl - guide_nm) <= half_window_nm
    x = wl[mask]
    z = y[mask]
    if len(x) < 4:
        return {"ok": False, "reason": "too few points"}
    i0 = int(np.argmax(z))
    amp0 = float(z[i0] - np.median(z))
    mu0 = float(x[i0])
    sigma0 = max(half_window_nm / 3.0, 2.0)
    baseline0 = float(np.median(z))
    try:
        popt, _ = curve_fit(
            gaussian,
            x,
            z,
            p0=(amp0, mu0, sigma0, baseline0),
            maxfev=8000,
        )
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "reason": str(exc)}
    amp, mu, sigma, baseline = map(float, popt)
    sigma = abs(sigma)
    fwhm = 2.0 * np.sqrt(2.0 * np.log(2.0)) * sigma
    yhat = gaussian(x, *popt)
    rmse = float(np.sqrt(np.mean((z - yhat) ** 2)))
    return {
        "ok": True,
        "amp": amp,
        "mu_nm": mu,
        "sigma_nm": sigma,
        "baseline": baseline,
        "fwhm_nm": fwhm,
        "rmse": rmse,
        "x": x,
        "y": z,
        "yhat": yhat,
        "delta_nm": mu - guide_nm,
    }


def savgol_bundle(y: np.ndarray, *, window: int, poly: int = 2) -> Optional[dict[str, Any]]:
    n = len(y)
    if window % 2 == 0:
        window -= 1
    window = min(window, n if n % 2 == 1 else n - 1)
    if window < poly + 2:
        return None
    return {
        "window": window,
        "smooth": savgol_filter(y, window_length=window, polyorder=poly, deriv=0),
        "d1": savgol_filter(y, window_length=window, polyorder=poly, deriv=1),
        "d2": savgol_filter(y, window_length=window, polyorder=poly, deriv=2),
    }


def derivative_peak_nm(
    wl: np.ndarray, d1: np.ndarray, guide_nm: float, half_window_nm: float
) -> Optional[float]:
    mask = np.abs(wl - guide_nm) <= half_window_nm
    x = wl[mask]
    g = d1[mask]
    if len(x) < 2:
        return None
    for i in range(len(g) - 1):
        if g[i] >= 0 >= g[i + 1] and g[i] != g[i + 1]:
            t = g[i] / (g[i] - g[i + 1])
            return float(x[i] + t * (x[i + 1] - x[i]))
    return float(x[np.argmin(np.abs(g))])


def spatial_fft(y: np.ndarray, d_lambda_nm: float = 2.0):
    y = np.asarray(y, dtype=float)
    y = y - np.mean(y)
    x = np.arange(len(y), dtype=float)
    coef = np.polyfit(x, y, 1)
    y = y - np.polyval(coef, x)
    spec = np.fft.rfft(y)
    freqs = np.fft.rfftfreq(len(y), d=d_lambda_nm)
    return freqs, np.abs(spec), y


def hf_power(freqs: np.ndarray, mag: np.ndarray, f_cut: float = 0.08) -> float:
    mask = freqs >= f_cut
    if not np.any(mask):
        return float("nan")
    return float(np.trapezoid(mag[mask] ** 2, freqs[mask]))


def stack_vectors(runs: list[dict], key: str) -> tuple[np.ndarray, list[str]]:
    mats, labels = [], []
    for r in runs:
        if key == "residual":
            v = r["residual"]
        else:
            v = r["spectrum"]["corrected"].to_numpy(dtype=float)
        mats.append(v)
        labels.append(r["stamp"])
    n = min(len(v) for v in mats)
    return np.vstack([v[:n] for v in mats]), labels


def pca_svd(X: np.ndarray, n_components: int = 2):
    Xc = X - X.mean(axis=0, keepdims=True)
    U, S, Vt = np.linalg.svd(Xc, full_matrices=False)
    scores = U[:, :n_components] * S[:n_components]
    var = (S**2) / (len(X) - 1)
    explained = var / var.sum()
    return scores, explained, Vt


def summarize_block(df: pd.DataFrame, cols: list[str]) -> dict[str, Any]:
    out: dict[str, Any] = {"n": int(len(df))}
    for c in cols:
        s = pd.to_numeric(df[c], errors="coerce")
        out[f"{c}_mean"] = float(s.mean()) if len(s) else np.nan
        out[f"{c}_std"] = float(s.std(ddof=1)) if len(s) > 1 else 0.0
    return out


def u_expanded(std: float | None, n: int, k: float = 2.0) -> float | None:
    if n < 3 or std is None or not np.isfinite(std):
        return None
    return float(k * std / np.sqrt(n))
