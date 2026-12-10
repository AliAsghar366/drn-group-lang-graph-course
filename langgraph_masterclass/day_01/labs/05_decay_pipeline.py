"""Day 1 · Lab 5 (main lab) — The lab assistant, version 1: a decay-data pipeline.
load -> subtract_background -> summarise -> report.   Offline & deterministic.  Run: python 05_decay_pipeline.py"""
import math, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from typing_extensions import TypedDict
from langgraph.graph import END, START, StateGraph
from common import decay

# --8<-- [start:state]
class Run(TypedDict):
    path: str               # input: the CSV file of counts
    background_cps: float   # input: background measured with the source removed
    interval_s: float       # input: length of one counting bin
    times: list[float]
    counts: list[int]
    net: list[float]
    rate_cps: float
    rate_err_cps: float
    report: str
# --8<-- [end:state]

# --8<-- [start:nodes]
def load(run: Run) -> dict:
    times, counts = decay.read_csv(run["path"])
    return {"times": times, "counts": counts}              # a partial update: only the keys this node owns

def subtract_background(run: Run) -> dict:
    bg = run["background_cps"] * run["interval_s"]         # background counts per bin
    return {"net": [c - bg for c in run["counts"]]}

def summarise(run: Run) -> dict:
    total_time = len(run["counts"]) * run["interval_s"]
    rate = sum(run["net"]) / total_time
    err = math.sqrt(sum(run["counts"])) / total_time       # Poisson: sigma(N) = sqrt(N)
    return {"rate_cps": round(rate, 2), "rate_err_cps": round(err, 2)}

def report(run: Run) -> dict:
    return {"report": f"{len(run['counts'])} bins, mean net rate {run['rate_cps']} +/- {run['rate_err_cps']} counts/s"}
# --8<-- [end:nodes]

# --8<-- [start:graph]
graph = (StateGraph(Run)
         .add_node("load", load).add_node("subtract_background", subtract_background)
         .add_node("summarise", summarise).add_node("report", report)
         .add_edge(START, "load").add_edge("load", "subtract_background")
         .add_edge("subtract_background", "summarise").add_edge("summarise", "report").add_edge("report", END)
         .compile())
# --8<-- [end:graph]

def start(path=decay.RUN1) -> dict:
    return {"path": str(path), "background_cps": decay.RUN1_BACKGROUND_CPS, "interval_s": 10.0}

def main() -> None:
    # --8<-- [start:run]
    for chunk in graph.stream(start(), stream_mode="updates", version="v2"):
        print("ran:", list(chunk["data"])[0])
    out = graph.invoke(start())
    print(out["report"])
    # --8<-- [end:run]
    print(graph.get_graph().draw_mermaid())

if __name__ == "__main__":
    main()
