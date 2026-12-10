"""Day 5 · Lab 7 (main lab) — The lab assistant, version 5: a Monte Carlo sweep with live progress.
Each run 'submits' a simulation to a stand-in cluster (await asyncio.sleep), then fits it. 40 runs fan out with Send,
run concurrently, and report progress through the custom stream.   Offline.  Run: python 07_monte_carlo_sweep.py"""
import asyncio, operator, statistics, sys, time, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from typing import Annotated
from typing_extensions import TypedDict
from langgraph.config import get_stream_writer
from langgraph.graph import END, START, StateGraph
from langgraph.types import Send
from common import decay

HALF_LIVES = [24.6, 55.6, 153.1, 185.9, 300.0, 600.0, 1200.0, 3257.0]   # seconds
STRENGTHS = [5, 10, 20, 40, 80]                                           # initial count rate, counts/s
CLUSTER_WAIT_S = 0.05                                                     # queue + run time on the 'cluster'


class Sweep(TypedDict):
    results: Annotated[list[dict], operator.add]
    table: list[str]


def plan(state: Sweep):
    return [Send("run_one", {"half_life": t, "strength": s, "seed": i})
            for i, (t, s) in enumerate((t, s) for t in HALF_LIVES for s in STRENGTHS)]


# --8<-- [start:run_one]
async def run_one(job: dict) -> dict:
    write = get_stream_writer()
    await asyncio.sleep(CLUSTER_WAIT_S)                         # waiting on the cluster: other runs proceed meanwhile
    interval = job["half_life"] / 15                            # 60 bins cover four half-lives
    t, c = decay.simulate_counts(job["half_life"], rate0_cps=job["strength"], background_cps=1.0,
                                 interval_s=interval, n_points=60, seed=job["seed"])
    r = decay.fit_exponential(t, c, background_counts=1.0 * interval)
    write({"finished": job["seed"] + 1})                        # progress goes to the caller, not into state
    return {"results": [dict(job, fitted=r["half_life_s"], sigma=r["sigma_s"],
                             pull=(r["half_life_s"] - job["half_life"]) / r["sigma_s"])]}
# --8<-- [end:run_one]


def summarise(state: Sweep) -> dict:
    rows = []
    for s in STRENGTHS:
        pulls = [r["pull"] for r in state["results"] if r["strength"] == s]
        rel = [r["sigma"] / r["half_life"] for r in state["results"] if r["strength"] == s]
        inside = sum(abs(p) < 2 for p in pulls) / len(pulls)
        rows.append(f"{s:>4} counts/s | mean pull {statistics.mean(pulls):+.2f} | within 2 sigma {inside:.0%} | precision {statistics.mean(rel):.1%}")
    return {"table": rows}


graph = (StateGraph(Sweep).add_node("run_one", run_one).add_node("summarise", summarise)
         .add_conditional_edges(START, plan, ["run_one"]).add_edge("run_one", "summarise").add_edge("summarise", END)
         .compile())


async def main() -> None:
    n = len(HALF_LIVES) * len(STRENGTHS)
    start, seen, final = time.perf_counter(), 0, None
    # --8<-- [start:stream]
    modes = ["custom", "values"]                       # progress events + the final state
    async for chunk in graph.astream({"results": [], "table": []}, stream_mode=modes, version="v2"):
        if chunk["type"] == "custom":
            seen += 1                                  # a real UI would move a progress bar
        else:
            final = chunk["data"]
    # --8<-- [end:stream]
    elapsed = time.perf_counter() - start
    print(f"progress events received : {seen} of {n}")
    print(f"runs overlapped          : {elapsed < 0.5 * n * CLUSTER_WAIT_S}  (one after another would take {n * CLUSTER_WAIT_S:.1f} s)")
    for row in final["table"]:
        print(row)


if __name__ == "__main__":
    asyncio.run(main())
