"""Day 2 · Lab 4 — Send: map-reduce / dynamic parallel fan-out.  Run: python 04_send_parallel.py"""
import operator
from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import END, START, StateGraph
from langgraph.types import Send


class State(TypedDict):
    topics: list[str]
    summaries: Annotated[list[str], operator.add]
    report: str


class WorkerInput(TypedDict):
    topic: str


# --8<-- [start:send]
def fan_out(state: State) -> list[Send]:
    return [Send("summarise", {"topic": t}) for t in state["topics"]]    # one worker per topic

def summarise(job: WorkerInput) -> dict:
    return {"summaries": [f"{job['topic']}: {len(job['topic'])} letters"]}
# --8<-- [end:send]


def combine(state: State) -> dict:
    return {"report": " | ".join(sorted(state["summaries"]))}


graph = (StateGraph(State).add_node("summarise", summarise).add_node("combine", combine)
         .add_conditional_edges(START, fan_out, ["summarise"])
         .add_edge("summarise", "combine").add_edge("combine", END).compile())


def main() -> None:
    out = graph.invoke({"topics": ["graphs", "state", "agents"], "summaries": [], "report": ""})
    print(out["report"])
    out = graph.invoke({"topics": ["a", "bb", "ccc", "dddd", "eeeee"], "summaries": [], "report": ""})
    print(len(out["summaries"]), "workers ran for 5 topics (fan-out size is decided at run time)")


if __name__ == "__main__":
    main()
