"""Day 6 · Lab 0 — Meet the unreliable agent. Run it and watch it misbehave.  Run: python 00_unreliable_agent.py"""
import eval_harness as h
from ticket_common import DATASET

def main() -> None:
    agent = h.load_agent()
    for case in DATASET:
        try:
            out = agent.run_ticket(case["text"], case["customer"])
            print(f"{case['id']} {case['text'][:34]!r:38} -> {out}")
        except Exception as e:
            print(f"{case['id']} {case['text'][:34]!r:38} -> CRASH {type(e).__name__}")

if __name__ == "__main__":
    main()
