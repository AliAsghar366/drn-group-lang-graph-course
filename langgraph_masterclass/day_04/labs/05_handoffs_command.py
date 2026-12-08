"""Day 4 · Lab 5 — Handoffs: specialists pass work to each other with Command(goto=...).  Run: python 05_handoffs_command.py"""
import operator
from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command

class State(TypedDict):
    topics: list[str]                       # work still to do, e.g. ["billing", "tech"]
    hops: int
    trail: Annotated[list[str], operator.add]

MAX_HOPS = 5

def specialist(name: str, resolves: str):
    # --8<-- [start:handoff]
    def node(state: State) -> Command:
        if state["hops"] >= MAX_HOPS:                              # guard against ping-pong
            note = f"{name}: too many hops -> escalate to a human"
            return Command(update={"trail": [note]}, goto=END)
        remaining = [t for t in state["topics"] if t != name]
        nxt = remaining[0] if remaining else END                   # hand off to the next specialist
        update = {"topics": remaining, "hops": state["hops"] + 1, "trail": [f"{name}: {resolves}"]}
        return Command(update=update, goto=nxt)
    # --8<-- [end:handoff]
    return node

def build():
    g = StateGraph(State).add_node("billing", specialist("billing", "refunded the invoice"))
    g.add_node("tech", specialist("tech", "restarted the service"))
    g.add_conditional_edges(START, lambda s: s["topics"][0], ["billing", "tech"])
    return g.compile()

def bad_build():
    """BUG demo: each specialist re-adds the other's topic, so work bounces forever."""
    def a(s: State) -> Command: return Command(update={"hops": s["hops"] + 1, "trail": ["a"]} if s["hops"] < MAX_HOPS else {"trail": ["a: too many hops -> escalate to a human"]}, goto="b" if s["hops"] < MAX_HOPS else END)
    def b(s: State) -> Command: return Command(update={"hops": s["hops"] + 1, "trail": ["b"]}, goto="a")
    return StateGraph(State).add_node("a", a).add_node("b", b).add_edge(START, "a").compile()

def main() -> None:
    out = build().invoke({"topics": ["billing", "tech"], "hops": 0, "trail": []})
    print("trail:", out["trail"])
    out = bad_build().invoke({"topics": [], "hops": 0, "trail": []})
    print("ping-pong guarded:", out["trail"][-1], f"(hops={out['hops']})")

if __name__ == "__main__":
    main()
