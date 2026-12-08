"""CLI:  python -m research_system.cli "your question" [--reject] [--ask] [--db file.db] [--out report.md] [--trace]
Env: RESEARCH_SOURCES_MODE=fixtures|live   LLM_MODE=offline|live (+LLM_MODEL)"""
import argparse, pathlib, sys
from .runner import make_app, run

def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("question"); ap.add_argument("--db", default=":memory:"); ap.add_argument("--thread", default="cli-1")
    ap.add_argument("--user", default="student"); ap.add_argument("--out"); ap.add_argument("--reject", action="store_true")
    ap.add_argument("--ask", action="store_true", help="ask for approval interactively"); ap.add_argument("--trace", action="store_true")
    a = ap.parse_args(argv)

    def on_event(c):
        if c["type"] == "custom": print(f"  … {c['data'].get('status')}")
        elif c["type"] == "updates":
            for node in c["data"]: print(f"  ✓ {node}")

    def decide(payload):
        if a.ask:
            print("\n--- REPORT PREVIEW ---\n" + payload["report_preview"] + f"\n--- QA: {payload['qa']} ---")
            return input("Approve and publish? [y/N] ").strip().lower() == "y"
        return not a.reject

    extra = None
    if a.trace:
        from langchain_core.tracers.run_collector import RunCollectorCallbackHandler
        collector = RunCollectorCallbackHandler(); extra = {"callbacks": [collector]}
    state = run(make_app(a.db), a.question, a.thread, a.user, decide, on_event, extra)
    print(f"\nstatus: {state['status']}\n")
    print(state["final"])
    if a.out: pathlib.Path(a.out).write_text(state["final"]); print(f"\nsaved -> {a.out}")
    if a.trace:
        print("\ntrace (top-level runs):", [r.name for r in collector.traced_runs])
    return 0

if __name__ == "__main__":
    sys.exit(main())
