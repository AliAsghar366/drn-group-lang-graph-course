"""Day 3 · Lab 6 — Crash recovery: kill the process mid-run, restart, resume from the last checkpoint.
Run: python 06_crash_recovery.py      (it launches real worker processes of itself)"""
import os, sqlite3, subprocess, sys, tempfile, pathlib
from typing_extensions import TypedDict
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph

class State(TypedDict):
    done: list[str]

def build(db: str, log: str):
    def step(name, crash_on=None):
        def fn(state: State) -> dict:
            with open(log, "a") as f: f.write(f"{name} started (pid {'A' if os.getenv('CRASH') else 'B'})\n")
            if crash_on and os.getenv("CRASH") == crash_on:
                os._exit(1)                                   # simulate a hard crash (power cut / OOM kill)
            return {"done": state["done"] + [name]}
        return fn
    g = StateGraph(State)
    for n in ("fetch", "analyse", "report"): g.add_node(n, step(n, crash_on="analyse" if n == "analyse" else None))
    g.add_edge(START, "fetch").add_edge("fetch", "analyse").add_edge("analyse", "report").add_edge("report", END)
    return g.compile(checkpointer=SqliteSaver(sqlite3.connect(db, check_same_thread=False)))

def worker(mode: str, db: str, log: str) -> None:
    graph = build(db, log); cfg = {"configurable": {"thread_id": "job-1"}}
    # --8<-- [start:durability]
    if mode == "start":
        graph.invoke({"done": []}, cfg, durability="sync")       # write each checkpoint BEFORE moving on
    else:
        print("resuming; next =", graph.get_state(cfg).next)
        out = graph.invoke(None, cfg, durability="sync")         # None = 'continue where you stopped'
        print("finished:", out["done"])
    # --8<-- [end:durability]

def main() -> None:
    d = pathlib.Path(tempfile.mkdtemp()); db, log = str(d / "ckpt.db"), str(d / "run.log")
    me = [sys.executable, __file__]
    r1 = subprocess.run(me + ["start", db, log], env={**os.environ, "CRASH": "analyse"}, capture_output=True, text=True)
    print("run 1 exit code:", r1.returncode, "(crashed during 'analyse')")
    r2 = subprocess.run(me + ["resume", db, log], env={k: v for k, v in os.environ.items() if k != "CRASH"}, capture_output=True, text=True)
    print(r2.stdout.strip())
    print("execution log:"); print(pathlib.Path(log).read_text().replace("(pid A)", "(first run)").replace("(pid B)", "(after restart)").rstrip())

if __name__ == "__main__":
    worker(*sys.argv[1:4]) if len(sys.argv) == 4 else main()
