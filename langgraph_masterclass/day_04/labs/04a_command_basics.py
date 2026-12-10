"""Day 4 · Lab 4a — Command: update state AND choose the next node in one return (moved here from Day 2).  Run: python 04a_command_basics.py"""
from typing import Literal
from typing_extensions import TypedDict
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command


class State(TypedDict):
    amount: int
    verdict: str


# --8<-- [start:node]
def triage(state: State) -> Command[Literal["auto_approve", "manual_review"]]:
    small = state["amount"] <= 100
    return Command(
        update={"verdict": "small" if small else "large"},     # state change ...
        goto="auto_approve" if small else "manual_review",     # ... and routing, in one return value
    )
# --8<-- [end:node]


def auto_approve(s: State) -> dict:   return {"verdict": s["verdict"] + " -> approved automatically"}
def manual_review(s: State) -> dict:  return {"verdict": s["verdict"] + " -> sent to a human"}


graph = (StateGraph(State).add_node("triage", triage).add_node("auto_approve", auto_approve)
         .add_node("manual_review", manual_review).add_edge(START, "triage")      # no add_edge out of triage!
         .add_edge("auto_approve", END).add_edge("manual_review", END).compile())


def main() -> None:
    for amt in (40, 5000):
        print(amt, "->", graph.invoke({"amount": amt, "verdict": ""})["verdict"])


if __name__ == "__main__":
    main()
