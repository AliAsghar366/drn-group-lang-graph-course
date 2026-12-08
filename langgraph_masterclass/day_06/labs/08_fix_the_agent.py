"""Day 6 · Lab 8 (main lab) — Test, trace, evaluate, improve. Edit agent_under_test.py until the score hits 1.000.
Run: python 08_fix_the_agent.py     (set AGENT_PATH=<file> to score a different implementation)"""
import pathlib, eval_harness as h
from ticket_common import DATASET

def main() -> None:
    report = h.evaluate(h.load_agent().run_ticket, DATASET)
    print(h.table(report))
    g = h.gate(report["score"], pathlib.Path(__file__).with_name("baseline.json"))
    print(f"regression gate vs baseline {g['baseline']:.3f}: {'PASS' if g['passed'] else 'BLOCK MERGE'} | goal: 1.000")

if __name__ == "__main__":
    main()
