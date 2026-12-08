"""Day 2 · Lab 2 — Reducers: what happens when two nodes write the same key.  Run: python 02_reducers.py"""
import operator
from typing import Annotated
from typing_extensions import TypedDict
from langgraph.errors import InvalidUpdateError
from langgraph.graph import END, START, StateGraph


# --8<-- [start:schemas]
def merge_unique(old: list, new: list) -> list:          # a custom reducer: (old, new) -> merged
    return old + [x for x in new if x not in old]

class Plain(TypedDict):
    notes: list[str]                                     # no reducer: last writer would win

class Appending(TypedDict):
    notes: Annotated[list[str], operator.add]            # reducer: lists are concatenated

class Unique(TypedDict):
    notes: Annotated[list[str], merge_unique]            # reducer: concatenated without duplicates
# --8<-- [end:schemas]


def a(s): return {"notes": ["alpha", "shared"]}
def b(s): return {"notes": ["beta", "shared"]}


def build(schema):
    g = StateGraph(schema).add_node("a", a).add_node("b", b)
    g.add_edge(START, "a").add_edge(START, "b").add_edge("a", END).add_edge("b", END)   # a and b run in parallel
    return g.compile()


def main() -> None:
    try:
        build(Plain).invoke({"notes": []})
    except InvalidUpdateError:
        print("Plain     : InvalidUpdateError (two parallel writers, no reducer)")
    print("Appending :", sorted(build(Appending).invoke({"notes": []})["notes"]))
    print("Unique    :", sorted(build(Unique).invoke({"notes": []})["notes"]))


if __name__ == "__main__":
    main()
