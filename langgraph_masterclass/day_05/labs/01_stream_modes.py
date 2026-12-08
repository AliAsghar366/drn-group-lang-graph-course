"""Day 5 · Lab 1 — Stream modes: values, updates, tasks, checkpoints, debug.  Run: python 01_stream_modes.py"""
import operator
from collections import Counter
from typing import Annotated
from typing_extensions import TypedDict
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph

class State(TypedDict):
    n: int
    log: Annotated[list[str], operator.add]

def a(s): return {"n": s["n"] + 1, "log": ["a"]}
def b(s): return {"n": s["n"] * 10, "log": ["b"]}
graph = (StateGraph(State).add_node("a", a).add_node("b", b).add_edge(START, "a").add_edge("a", "b").add_edge("b", END)
         .compile(checkpointer=InMemorySaver()))

def main() -> None:
    inp = {"n": 1, "log": []}
    # --8<-- [start:modes]
    print("values (full state after each step):")
    for c in graph.stream(inp, {"configurable": {"thread_id": "1"}}, stream_mode="values", version="v2"):
        print("   ", c["data"])
    print("updates (only what each node changed):")
    for c in graph.stream(inp, {"configurable": {"thread_id": "2"}}, stream_mode="updates", version="v2"):
        print("   ", c["data"])
    # --8<-- [end:modes]
    for mode in ("tasks", "checkpoints", "debug"):                         # need a checkpointer
        n = Counter(c["type"] for c in graph.stream(inp, {"configurable": {"thread_id": mode}}, stream_mode=mode, version="v2"))
        print(f"{mode:>11}: {dict(n)}")
    # --8<-- [start:multi]
    types = [c["type"] for c in graph.stream(inp, {"configurable": {"thread_id": "m"}}, stream_mode=["updates", "values"], version="v2")]
    print("several modes at once, each chunk is tagged:", types)
    # --8<-- [end:multi]

if __name__ == "__main__":
    main()
