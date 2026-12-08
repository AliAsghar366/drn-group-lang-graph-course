"""Day 5 · Lab 4 — Async graphs: concurrency, and the blocking-call bug.  Run: python 04_async_graph.py"""
import asyncio, time
from typing_extensions import TypedDict
from langgraph.graph import END, START, StateGraph

class State(TypedDict):
    q: str
    a: str

DELAY = 0.2

async def slow_io(s: State) -> dict:                 # async node: awaiting hands the event loop to other requests
    await asyncio.sleep(DELAY)
    return {"a": s["q"].upper()}

async def blocking_bug(s: State) -> dict:            # BUG: time.sleep blocks the WHOLE event loop
    time.sleep(DELAY)
    return {"a": s["q"].upper()}

def make(fn): return StateGraph(State).add_node("n", fn).add_edge(START, "n").add_edge("n", END).compile()

async def timed(graph, n=5):
    t = time.perf_counter()
    # --8<-- [start:gather]
    results = await asyncio.gather(*(graph.ainvoke({"q": f"req{i}", "a": ""}) for i in range(n)))   # n requests at once
    # --8<-- [end:gather]
    return time.perf_counter() - t, results

async def main() -> None:
    good, res = await timed(make(slow_io)); bad, _ = await timed(make(blocking_bug))
    seq = 5 * DELAY
    print("answers          :", [r["a"] for r in res])
    print("async nodes      : 5 requests overlapped ->", good < seq * 0.6)
    print("blocking time.sleep: requests serialised ->", bad > seq * 0.9)

if __name__ == "__main__":
    asyncio.run(main())
