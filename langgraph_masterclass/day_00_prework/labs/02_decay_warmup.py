"""Day 0 · Pre-work 2 — Science warm-up: simulate decay counts and fit the half-life with numpy.
Run: python 02_decay_warmup.py   (no LangGraph yet; this is the maths the lab assistant automates all week)"""
import math, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
import numpy as np
from common import decay

TRUE_HALF_LIFE = 153.1            # seconds, Ba-137m

def main() -> None:
    times, counts = decay.simulate_counts(TRUE_HALF_LIFE, background_cps=0.0, n_points=30, seed=7)
    print("first counts   :", counts[:6])
    # --8<-- [start:fit]
    t, y = np.array(times), np.array(counts, dtype=float)
    slope, intercept = np.polyfit(t, np.log(y), 1)        # log(counts) is a straight line in time
    half_life = math.log(2) / -slope
    # --8<-- [end:fit]
    print(f"plain polyfit  : {half_life:.1f} s")
    r = decay.fit_exponential(times, counts)               # the course helper adds weights and an uncertainty
    print(f"course helper  : {r['half_life_s']} +/- {r['sigma_s']} s (true {TRUE_HALF_LIFE} s)")
    print(f"within 2 sigma : {decay.pull(r['half_life_s'], r['sigma_s'], TRUE_HALF_LIFE) < 2}")

if __name__ == "__main__":
    main()
