"""Day 2 · Lab 5 — Loops, termination conditions and the recursion limit.  Run: python 05_loops_termination.py"""
from typing import Literal
from typing_extensions import TypedDict
from langgraph.errors import GraphRecursionError
from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    draft: str
    rounds: int


def improve(s: State) -> dict:
    return {"draft": s["draft"] + "+", "rounds": s["rounds"] + 1}


# --8<-- [start:loop]
def good_enough(s: State) -> Literal["improve", "__end__"]:
    return END if s["rounds"] >= 3 else "improve"       # termination condition lives in the router

loop = (StateGraph(State).add_node("improve", improve)
        .add_edge(START, "improve").add_conditional_edges("improve", good_enough).compile())
# --8<-- [end:loop]


# --8<-- [start:broken]
def never_done(s: State) -> Literal["improve", "__end__"]:
    return "improve"                                     # BUG: nothing ever returns END

runaway = (StateGraph(State).add_node("improve", improve)
           .add_edge(START, "improve").add_conditional_edges("improve", never_done).compile())
# --8<-- [end:broken]


def main() -> None:
    print("loop   :", loop.invoke({"draft": "v", "rounds": 0}))
    try:
        # --8<-- [start:limit]
        runaway.invoke({"draft": "v", "rounds": 0}, {"recursion_limit": 6})
        # --8<-- [end:limit]
    except GraphRecursionError:
        print("runaway: GraphRecursionError after 6 super-steps (the safety net worked)")


if __name__ == "__main__":
    main()
