"""Day 4 · Lab 4 — Subgraphs: shared-key vs different-schema.  Run: python 04_subgraph.py"""
from typing_extensions import TypedDict
from langgraph.graph import END, START, StateGraph

class Parent(TypedDict):
    text: str

# ---- Pattern A: parent and subgraph SHARE the key "text" -> pass the compiled subgraph as a node
class Shared(TypedDict):
    text: str

def exclaim(s: Shared) -> dict: return {"text": s["text"] + "!"}

shared_sub = StateGraph(Shared).add_node("exclaim", exclaim).add_edge(START, "exclaim").add_edge("exclaim", END).compile()

# --8<-- [start:shared]
parent_a = (StateGraph(Parent).add_node("inner", shared_sub)          # <- compiled graph used directly
            .add_edge(START, "inner").add_edge("inner", END).compile())
# --8<-- [end:shared]

# ---- Pattern B: DIFFERENT schemas -> call the subgraph inside a wrapper node and map state yourself
class Private(TypedDict):
    words: list[str]

def count(s: Private) -> dict:  return {"words": [str(len(s["words"]))]}
private_sub = StateGraph(Private).add_node("count", count).add_edge(START, "count").add_edge("count", END).compile()

# --8<-- [start:wrapper]
def call_private(state: Parent) -> dict:
    out = private_sub.invoke({"words": state["text"].split()})        # map parent -> child ...
    return {"text": f"{state['text']} ({out['words'][0]} words)"}      # ... and child -> parent
parent_b = StateGraph(Parent).add_node("inner", call_private).add_edge(START, "inner").add_edge("inner", END).compile()
# --8<-- [end:wrapper]

def main() -> None:
    print("A (shared keys)    :", parent_a.invoke({"text": "hello"}))
    print("B (wrapper node)   :", parent_b.invoke({"text": "graphs make agents"}))
    # --8<-- [start:stream]
    for c in parent_a.stream({"text": "hi"}, stream_mode="updates", subgraphs=True, version="v2"):
        depth = len(c["ns"])
        print(f"   ns depth {depth} ({'subgraph' if depth else 'parent'}):", c["data"])
    # --8<-- [end:stream]

if __name__ == "__main__":
    main()
