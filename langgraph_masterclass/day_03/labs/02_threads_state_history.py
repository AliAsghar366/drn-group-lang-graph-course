"""Day 3 · Lab 2 — Looking inside: get_state, get_state_history, update_state, replay.  Run: python 02_threads_state_history.py"""
import operator
from typing import Annotated
from typing_extensions import TypedDict
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph

class State(TypedDict):
    n: int
    log: Annotated[list[str], operator.add]

def double(s): return {"n": s["n"] * 2, "log": ["double"]}
def plus_one(s): return {"n": s["n"] + 1, "log": ["plus_one"]}

graph = (StateGraph(State).add_node("double", double).add_node("plus_one", plus_one)
         .add_edge(START, "double").add_edge("double", "plus_one").add_edge("plus_one", END)
         .compile(checkpointer=InMemorySaver()))
cfg = {"configurable": {"thread_id": "t1"}}

def main() -> None:
    print("result:", graph.invoke({"n": 5, "log": []}, cfg))
    # --8<-- [start:history]
    for snap in reversed(list(graph.get_state_history(cfg))):      # oldest -> newest
        print(f"step {snap.metadata['step']:>2} | next={snap.next!s:<14} | values={snap.values}")
    # --8<-- [end:history]
    # --8<-- [start:fork]
    after_double = [s for s in graph.get_state_history(cfg) if s.next == ("plus_one",)][0]
    fork = graph.update_state(after_double.config, {"n": 100})      # edit the past -> a NEW checkpoint
    print("forked run:", graph.invoke(None, fork)["n"], "(edited n=100, then plus_one ran again)")
    # --8<-- [end:fork]
    print("thread head is now :", graph.get_state(cfg).values["n"], "| checkpoints kept:", len(list(graph.get_state_history(cfg))), "(a fork adds a branch; nothing is erased)")

if __name__ == "__main__":
    main()
