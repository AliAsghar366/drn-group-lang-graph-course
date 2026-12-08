"""Day 5 · Lab 3 — Custom progress events with get_stream_writer.  Run: python 03_custom_events.py"""
from typing_extensions import TypedDict
from langgraph.config import get_stream_writer
from langgraph.graph import END, START, StateGraph

class State(TypedDict):
    files: list[str]
    summary: str

# --8<-- [start:writer]
def process(state: State) -> dict:
    write = get_stream_writer()                                    # a channel to the caller, outside of state
    for i, f in enumerate(state["files"], 1):
        write({"progress": f"{i}/{len(state['files'])}", "file": f})
    return {"summary": f"processed {len(state['files'])} files"}
# --8<-- [end:writer]

graph = StateGraph(State).add_node("process", process).add_edge(START, "process").add_edge("process", END).compile()

def main() -> None:
    for c in graph.stream({"files": ["a.txt", "b.txt", "c.txt"], "summary": ""}, stream_mode=["custom", "updates"], version="v2"):
        print(f"{c['type']:>8}:", c["data"])

if __name__ == "__main__":
    main()
