"""Day 6 · Lab 5 — Regression testing: a stored baseline and a gate.  Run: python 05_regression.py"""
import pathlib, eval_harness as h

BASE = pathlib.Path(__file__).with_name("baseline.json")

def main() -> None:
    # --8<-- [start:gate]
    candidates = [("candidate A (improved)", 0.875),
                  ("candidate B (a 'cleanup' broke something)", 0.25)]
    for label, score in candidates:
        g = h.gate(score, BASE)
        verdict = "PASS" if g["passed"] else "BLOCK MERGE"
        print(f"{label:42} score={score:.3f} baseline={g['baseline']:.3f} -> {verdict}")
    # --8<-- [end:gate]

if __name__ == "__main__":
    main()
