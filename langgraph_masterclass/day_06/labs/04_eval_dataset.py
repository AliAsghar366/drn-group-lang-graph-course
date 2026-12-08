"""Day 6 · Lab 4 — Evaluation: dataset + target + evaluators -> a score per case.  Run: python 04_eval_dataset.py"""
import eval_harness as h
from ticket_common import DATASET

def main() -> None:
    print(f"dataset: {len(DATASET)} cases | evaluators: {[f.__name__[2:] for f in h.EVALUATORS]}")
    # --8<-- [start:run]
    report = h.evaluate(h.load_agent().run_ticket, DATASET)       # run the agent on every case, apply every evaluator
    # --8<-- [end:run]
    print(h.table(report))

if __name__ == "__main__":
    main()
