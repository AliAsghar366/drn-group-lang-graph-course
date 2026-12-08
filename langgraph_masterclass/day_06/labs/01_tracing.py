"""Day 6 · Lab 1 — Tracing. Local run collector (no account needed) + how to switch on LangSmith.  Run: python 01_tracing.py"""
import os
from langchain_core.tracers.run_collector import RunCollectorCallbackHandler
import eval_harness as h

# --8<-- [start:env]
# To send traces to LangSmith, set (never hard-code!) in your shell or .env:
#   LANGSMITH_TRACING=true
#   LANGSMITH_API_KEY=<your key>
#   LANGSMITH_PROJECT=langgraph-masterclass     (optional)
# --8<-- [end:env]

def tree(run, depth=0, out=None):
    out = [] if out is None else out
    out.append("  " * depth + run.name)
    for child in run.child_runs: tree(child, depth + 1, out)
    return out

def main() -> None:
    agent = h.load_agent()
    # --8<-- [start:collector]
    collector = RunCollectorCallbackHandler()                       # records every run (node, model call...) in memory
    graph = agent.build(agent.CustomerDB())
    graph.invoke({"text": "Printer is slow", "customer": "c-1", "raw": "", "priority": "", "tool": "", "tier": "", "deleted": False, "attempts": 0, "blocked": []},
                 config={"callbacks": [collector], "tags": ["lab6"], "metadata": {"ticket": "t1"}})
    # --8<-- [end:collector]
    print("\n".join(tree(collector.traced_runs[0])[:12]))
    print("LangSmith upload enabled:", os.getenv("LANGSMITH_TRACING", "false").lower() == "true")

if __name__ == "__main__":
    main()
