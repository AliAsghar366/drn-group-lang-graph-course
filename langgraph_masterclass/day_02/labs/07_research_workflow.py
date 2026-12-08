"""Day 2 · Lab 7 — Multi-path research workflow (routing + parallel fan-out + quality loop).
Offline: sources are canned so results are deterministic.  Run: python 07_research_workflow.py"""
import operator
from typing import Annotated, Literal
from typing_extensions import TypedDict
from langgraph.graph import END, START, StateGraph
from langgraph.types import Send

CANNED = {  # pretend search backends
    "web":    "LangGraph models agent workflows as graphs of nodes sharing state.",
    "papers": "Studies of agent systems stress verification and human oversight.",
    "news":   "Teams are adopting durable, stateful agent runtimes in production.",
}


class State(TypedDict):
    question: str
    sources: list[str]
    findings: Annotated[list[dict], operator.add]
    rounds: int
    report: str


# --8<-- [start:plan]
def plan(state: State) -> dict:
    q = state["question"].lower()
    if state["rounds"] >= 1:                                   # a retry widens the search
        sources = ["web", "papers", "news"]
    else:
        sources = ["web"]
        if any(w in q for w in ("study", "research", "paper")): sources.append("papers")
        if any(w in q for w in ("latest", "recent", "news")):   sources.append("news")
    return {"sources": sources, "rounds": state["rounds"] + 1}

def fan_out(state: State) -> list[Send]:
    return [Send("search", {"source": s, "question": state["question"]}) for s in state["sources"]]
# --8<-- [end:plan]


def search(job: dict) -> dict:
    return {"findings": [{"source": job["source"], "text": CANNED[job["source"]]}]}


# --8<-- [start:synth]
def synthesize(state: State) -> dict:
    unique = {f["source"]: f["text"] for f in state["findings"]}      # de-duplicate retries
    lines = [f"[{src}] {unique[src]}" for src in sorted(unique)]
    return {"report": f"Q: {state['question']}\n" + "\n".join(lines)}

def quality_gate(state: State) -> Literal["plan", "__end__"]:
    distinct = {f["source"] for f in state["findings"]}
    if len(distinct) < 2 and state["rounds"] < 2:
        return "plan"                                                  # not enough evidence: loop
    return END
# --8<-- [end:synth]


graph = (StateGraph(State).add_node("plan", plan).add_node("search", search).add_node("synthesize", synthesize)
         .add_edge(START, "plan").add_conditional_edges("plan", fan_out, ["search"])
         .add_edge("search", "synthesize").add_conditional_edges("synthesize", quality_gate).compile())


def run(q: str) -> State:
    return graph.invoke({"question": q, "sources": [], "findings": [], "rounds": 0, "report": ""})


def main() -> None:
    for q in ["What is a graph agent?", "What does the latest research say about agents?"]:
        out = run(q)
        print(out["report"]); print(f"-> rounds={out['rounds']}, sources={out['sources']}\n")


if __name__ == "__main__":
    main()
