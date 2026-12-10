"""Science helpers for the course's running example: a virtual lab assistant for radioactive decay.

Pure numpy, deterministic (every random draw takes a seed), so labs and tests give the same numbers everywhere.
Used by the decay labs on Days 0-7. Nothing here knows about LangGraph: the graphs call these functions from nodes
and tools, exactly as a research workflow would call your own analysis code.
"""
from __future__ import annotations

import csv
import math
import pathlib
from typing import Iterable

import numpy as np

LN2 = math.log(2)
DATA = pathlib.Path(__file__).with_name("data")
RUN1 = DATA / "ba137m_run1.csv"            # 60 bins of 10 s from a Ba-137m source (simulated, seed 2)
RUN1_GLITCH = DATA / "ba137m_glitch.csv"   # the same run with one burst of electrical noise at t = 70 s
RUN1_BACKGROUND_CPS = 3.0                  # background measured separately, source removed

# Accepted half-lives in seconds, rounded to 4 significant figures (ENSDF/NNDC values; re-check before teaching).
REFERENCE_HALF_LIVES_S = {
    "Ag-110": 24.6,
    "Rn-220": 55.6,
    "Ba-137m": 153.1,
    "Po-218": 185.9,
    "In-116m": 3257.0,
}


# ---------- data -------------------------------------------------------------------------------------------------
def simulate_counts(half_life_s: float, *, rate0_cps: float = 40.0, background_cps: float = 0.5,
                    interval_s: float = 10.0, n_points: int = 30, dead_time_s: float = 0.0, seed: int = 0):
    """Counts per interval from a decaying source plus a flat background (Poisson noise).

    dead_time_s > 0 applies non-paralysable dead time, which removes counts when the rate is high (early points).
    Returns (times_s, counts) as plain lists, times at the start of each interval.
    """
    rng = np.random.default_rng(seed)
    t = np.arange(n_points) * interval_s
    lam = LN2 / half_life_s
    true_rate = rate0_cps * np.exp(-lam * (t + interval_s / 2)) + background_cps
    seen_rate = true_rate / (1 + true_rate * dead_time_s)
    counts = rng.poisson(seen_rate * interval_s)
    return [float(x) for x in t], [int(c) for c in counts]


def write_csv(path, times: Iterable[float], counts: Iterable[int]) -> None:
    with open(path, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["time_s", "counts"])
        for t, c in zip(times, counts):
            w.writerow([f"{t:g}", c])


def read_csv(path):
    """Read a two-column CSV (time_s, counts) into two lists."""
    times, counts = [], []
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            times.append(float(row["time_s"])); counts.append(int(row["counts"]))
    return times, counts


# ---------- fitting ----------------------------------------------------------------------------------------------
def _loglinear(t, y, w):
    """Weighted straight-line fit of log(y) = a + b t. Returns (a, b, sigma_b)."""
    S, St, Stt = w.sum(), (w * t).sum(), (w * t * t).sum()
    Sy, Sty = (w * np.log(y)).sum(), (w * t * np.log(y)).sum()
    delta = S * Stt - St ** 2
    b = (S * Sty - St * Sy) / delta
    a = (Stt * Sy - St * Sty) / delta
    return a, b, math.sqrt(S / delta)


def chi2_reduced(counts, model, n_params: int) -> float:
    c, m = np.asarray(counts, float), np.asarray(model, float)
    dof = max(len(c) - n_params, 1)
    return float(((c - m) ** 2 / np.maximum(m, 1.0)).sum() / dof)


def _result(model, half_life, sigma, chi2, n, **extra):
    return dict(model=model, half_life_s=round(float(half_life), 2), sigma_s=round(float(sigma), 2),
                chi2_red=round(float(chi2), 2), n_points=n, **extra)


def fit_exponential(times, counts, background_counts: float = 0.0) -> dict:
    """Single exponential on (counts - background). Poisson weights: var(log y) ~ 1/y."""
    t, c = np.asarray(times, float), np.asarray(counts, float)
    y = c - background_counts
    keep = y > 0
    a, b, sb = _loglinear(t[keep], y[keep], np.maximum(y[keep], 1.0))
    if b >= 0:
        raise ValueError("counts do not decay: fitted slope is not negative")
    model = np.exp(a + b * t) + background_counts
    return _result("exponential", LN2 / -b, LN2 * sb / b ** 2, chi2_reduced(c, model, 2), int(keep.sum()))


def fit_exp_plus_background(times, counts, steps: int = 200) -> dict:
    """Exponential plus a constant background, found by a grid search over the background level."""
    c = np.asarray(counts, float)
    best = None
    for bg in np.linspace(0.0, 0.95 * c.min(), steps):
        try:
            r = fit_exponential(times, counts, background_counts=bg)
        except ValueError:
            continue
        r["chi2_red"] = round(r["chi2_red"] * (len(c) - 2) / max(len(c) - 3, 1), 2)   # one more parameter
        if best is None or r["chi2_red"] < best["chi2_red"]:
            best = dict(r, model="exp+background", background_counts=round(float(bg), 2))
    if best is None:
        raise ValueError("no background level gives a decaying fit")
    return best


def fit_constant(times, counts) -> dict:
    """The 'nothing is decaying' null model: a flat line at the mean."""
    c = np.asarray(counts, float)
    return _result("constant", float("inf"), 0.0, chi2_reduced(c, np.full_like(c, c.mean()), 1), len(c))


FITTERS = {"exponential": fit_exponential, "exp+background": fit_exp_plus_background, "constant": fit_constant}


# ---------- reference lookup and checks ----------------------------------------------------------------------------
def nearest_isotope(half_life_s: float) -> tuple[str, float]:
    """The reference isotope whose half-life is closest (in log space) to the measured one."""
    name = min(REFERENCE_HALF_LIVES_S, key=lambda k: abs(math.log(REFERENCE_HALF_LIVES_S[k] / half_life_s)))
    return name, REFERENCE_HALF_LIVES_S[name]


def pull(measured: float, sigma: float, reference: float) -> float:
    """How many standard deviations the measurement sits from the reference value."""
    return abs(measured - reference) / sigma if sigma > 0 else float("inf")


# ---------- stretch: a quantum example -----------------------------------------------------------------------------
H_BAR = 1.054571817e-34      # J s
EV = 1.602176634e-19          # J
M_ELECTRON = 9.1093837015e-31 # kg


def particle_in_box_energy_ev(n: int, width_m: float, mass_kg: float = M_ELECTRON) -> float:
    """Energy of level n for a particle in a 1D infinite square well: E_n = n^2 pi^2 hbar^2 / (2 m L^2)."""
    if n < 1:
        raise ValueError("n starts at 1")
    return n ** 2 * math.pi ** 2 * H_BAR ** 2 / (2 * mass_kg * width_m ** 2) / EV
