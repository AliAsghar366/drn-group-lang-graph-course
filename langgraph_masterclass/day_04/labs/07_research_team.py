"""Day 4 · Lab 7 (main lab) — Multi-agent research team: supervisor + researcher + analyst + reviewer.
Offline & deterministic.  Run: python 07_research_team.py"""
import operator, re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from typing import Annotated
from typing_extensions import TypedDict
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command
from common import get_chat_model
from common.demo import tool_caller

CORPUS = {
    "n1": "Graphs let agents branch, loop and pause.",
    "n2": "Checkpointers save state so runs can resume.",
    "n3": "Interrupts add human approval to a workflow.",
}

@tool
def search_corpus(query: str) -> str:
    """Search the corpus and return matching notes as '[id] text' lines."""
    return "\n".join(f"[{k}] {v}" for k, v in CORPUS.items())

class State(TypedDict):
    question: str
    notes: list[str]
    analysis: str
    review: str
    revisions: int
    trail: Annotated[list[str], operator.add]

# --8<-- [start:agents]
researcher_llm = get_chat_model(responder=tool_caller("search_corpus", {"query": "agents"}, lambda t: t))
researcher = create_agent(researcher_llm, tools=[search_corpus],
                          system_prompt="Find evidence. Return notes only.")

def analyst_policy(messages):                      # stand-in for an LLM: first draft is thin, revision is thorough
    prompt = messages[-1].content
    ids = re.findall(r"\[(n\d)\]", prompt)
    revision = int(re.search(r"revision: (\d+)", prompt).group(1))
    used = ids[:1] if revision == 0 else ids
    return "Analysis: " + " ".join(f"{CORPUS[i]} [{i}]" for i in used)
analyst_model = get_chat_model(responder=analyst_policy)

def reviewer_rule(analysis: str) -> str:           # a rule here; in production an LLM-as-judge (Day 6)
    cited = set(re.findall(r"\[(n\d)\]", analysis))
    return "APPROVE" if len(cited) >= 2 else "REVISE: cite at least two sources"
# --8<-- [end:agents]

def researcher_node(state: State) -> Command:
    out = researcher.invoke({"messages": [HumanMessage(state["question"])]})
    notes = out["messages"][-1].content.splitlines()
    return Command(update={"notes": notes, "trail": [f"researcher: found {len(notes)} notes"]}, goto="supervisor")

def analyst_node(state: State) -> Command:
    # --8<-- [start:context]
    prompt = "\n".join(state["notes"]) + f"\nrevision: {state['revisions']}"        # the analyst sees ONLY notes + counter
    analysis = analyst_model.invoke([HumanMessage(prompt)]).content                 # not the researcher's messages, not the trail
    # --8<-- [end:context]
    return Command(update={"analysis": analysis, "revisions": state["revisions"] + 1, "review": "", "trail": ["analyst: wrote analysis"]}, goto="supervisor")

def reviewer_node(state: State) -> Command:
    verdict = reviewer_rule(state["analysis"])
    return Command(update={"review": verdict, "trail": [f"reviewer: {verdict}"]}, goto="supervisor")

# --8<-- [start:supervisor]
def supervisor(state: State) -> Command:
    if not state["notes"]:                         return Command(goto="researcher")
    if not state["analysis"] or (state["review"].startswith("REVISE") and state["revisions"] < 3):
                                                   return Command(goto="analyst")
    if not state["review"]:                        return Command(goto="reviewer")
    return Command(update={"trail": [f"supervisor: finish ({state['review']})"]}, goto=END)
# --8<-- [end:supervisor]

graph = (StateGraph(State).add_node("supervisor", supervisor).add_node("researcher", researcher_node)
         .add_node("analyst", analyst_node).add_node("reviewer", reviewer_node).add_edge(START, "supervisor").compile())

def run(question: str) -> State:
    return graph.invoke({"question": question, "notes": [], "analysis": "", "review": "", "revisions": 0, "trail": []})

def main() -> None:
    out = run("What do agent graphs give us?")
    for line in out["trail"]: print(" ", line)
    print("final analysis:", out["analysis"])

if __name__ == "__main__":
    main()
