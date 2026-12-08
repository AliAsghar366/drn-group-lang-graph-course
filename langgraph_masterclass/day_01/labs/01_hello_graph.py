"""Day 1 · Lab 1 — Hello, graph.

Two workers (nodes) pass a shared whiteboard (state) along conveyor belts (edges).
Runs fully offline: no API key, no LLM.

    python 01_hello_graph.py
"""
import operator
from typing import Annotated

from typing_extensions import TypedDict
from langgraph.graph import END, START, StateGraph


# --8<-- [start:state]
class State(TypedDict):
    text: str                                 # overwritten by each update
    log: Annotated[list[str], operator.add]   # appended to (reducer)
# --8<-- [end:state]


# --8<-- [start:nodes]
def clean(state: State) -> dict:
    return {"text": state["text"].strip(), "log": ["clean"]}


def shout(state: State) -> dict:
    return {"text": state["text"].upper() + "!", "log": ["shout"]}
# --8<-- [end:nodes]


# --8<-- [start:build]
builder = StateGraph(State)
builder.add_node("clean", clean)
builder.add_node("shout", shout)
builder.add_edge(START, "clean")
builder.add_edge("clean", "shout")
builder.add_edge("shout", END)
graph = builder.compile()
# --8<-- [end:build]


def main() -> None:
    # --8<-- [start:run]
    result = graph.invoke({"text": "  hello langgraph  ", "log": []}, version="v2")
    print("final state:", result.value)
    for step in graph.stream({"text": " hi ", "log": []}, stream_mode="updates", version="v2"):
        print("update:", step["data"])
    # --8<-- [end:run]
    print("nodes:", list(graph.get_graph().nodes))


if __name__ == "__main__":
    main()
