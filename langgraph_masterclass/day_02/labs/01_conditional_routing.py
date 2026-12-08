"""Day 2 · Lab 1 — Conditional edges: one input, three paths.  Run: python 01_conditional_routing.py"""
from typing import Literal
from typing_extensions import TypedDict
from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    text: str
    answer: str


# --8<-- [start:router]
def route(state: State) -> Literal["answer_question", "run_command", "small_talk"]:
    t = state["text"].strip().lower()
    if t.endswith("?"):
        return "answer_question"
    if t.startswith("/"):
        return "run_command"
    return "small_talk"
# --8<-- [end:router]


def answer_question(s: State) -> dict: return {"answer": "Let me look that up."}
def run_command(s: State) -> dict:     return {"answer": f"Running {s['text']}"}
def small_talk(s: State) -> dict:      return {"answer": "Nice chatting!"}


# --8<-- [start:graph]
builder = StateGraph(State)
for fn in (answer_question, run_command, small_talk):
    builder.add_node(fn.__name__, fn)
builder.add_conditional_edges(START, route)          # the router picks the next node
for name in ("answer_question", "run_command", "small_talk"):
    builder.add_edge(name, END)
graph = builder.compile()
# --8<-- [end:graph]


def main() -> None:
    for text in ["What is a node?", "/deploy", "good morning"]:
        trace = [list(u)[0] for u in (c["data"] for c in graph.stream({"text": text, "answer": ""}, stream_mode="updates", version="v2"))]
        print(f"{text!r:18} -> {trace[0]:16} -> {graph.invoke({'text': text, 'answer': ''})['answer']}")


if __name__ == "__main__":
    main()
