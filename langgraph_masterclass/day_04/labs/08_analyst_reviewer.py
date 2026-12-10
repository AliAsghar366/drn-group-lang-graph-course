"""Day 4 · Lab 8 (main lab) — The lab assistant, version 4: an analyst agent with tools and a reviewer that hands
work back with Command until the answer has a unit, an uncertainty and agrees with the reference.
Offline & deterministic (a scripted policy stands in for the LLM).  Run: python 08_analyst_reviewer.py"""
import operator, re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from typing import Annotated, Literal
from typing_extensions import TypedDict
from langchain.agents import create_agent
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langchain_core.tools import tool
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command
from common import decay, get_chat_model

DATASETS = {"ba137m_run1": decay.RUN1}

# --8<-- [start:tools]
@tool
def fit_half_life(dataset: str, background_cps: float) -> str:
    """Fit an exponential to a counts dataset after subtracting the background
    (counts/s). Returns the half-life in seconds with its 1-sigma uncertainty."""
    times, counts = decay.read_csv(DATASETS[dataset])
    r = decay.fit_exponential(times, counts, background_counts=background_cps * 10.0)
    return f"{r['half_life_s']} +/- {r['sigma_s']} s"

@tool
def lookup_reference(half_life_s: float) -> str:
    """Return the reference isotope whose half-life (s) is closest to the value."""
    name, ref = decay.nearest_isotope(half_life_s)
    return f"{name}: {ref} s"

Unit = Literal["s", "min", "h"]

@tool
def convert_units(value: float, from_unit: Unit, to_unit: Unit) -> float:
    """Convert a time between seconds (s), minutes (min) and hours (h)."""
    factor = {"s": 1, "min": 60, "h": 3600}
    return round(value * factor[from_unit] / factor[to_unit], 4)
# --8<-- [end:tools]

TOOLS = [fit_half_life, lookup_reference, convert_units]


# --8<-- [start:policy]
def analyst_policy(messages):
    """Stand-in for an LLM: decide the next tool call from what has happened so far."""
    done = {m.name: m.content for m in messages if isinstance(m, ToolMessage)}
    prompt = next(m.content for m in messages if isinstance(m, HumanMessage))
    revision = int(re.search(r"revision: (\d+)", prompt).group(1))
    if "fit_half_life" not in done:
        return AIMessage("", tool_calls=[{"name": "fit_half_life", "id": "c1", "args": {"dataset": "ba137m_run1", "background_cps": 3.0}}])
    value, sigma = map(float, re.findall(r"[\d.]+", done["fit_half_life"])[:2])
    if "lookup_reference" not in done:
        return AIMessage("", tool_calls=[{"name": "lookup_reference", "id": "c2", "args": {"half_life_s": value}}])
    if "convert_units" not in done:
        return AIMessage("", tool_calls=[{"name": "convert_units", "id": "c3", "args": {"value": value, "from_unit": "s", "to_unit": "min"}}])
    ref = done["lookup_reference"]
    if revision == 0:                                   # first draft forgets the uncertainty, as drafts do
        return AIMessage(f"Half-life {value} s ({done['convert_units']} min); closest reference {ref}.")
    return AIMessage(f"Half-life {value} +/- {sigma} s ({done['convert_units']} min); closest reference {ref}.")
# --8<-- [end:policy]

analyst = create_agent(get_chat_model(responder=analyst_policy), tools=TOOLS,
                       system_prompt="You analyse decay data. Always report a unit and an uncertainty.")


class Team(TypedDict):
    question: str
    answer: str
    note: str
    revisions: int
    trail: Annotated[list[str], operator.add]


def analyst_node(state: Team) -> Command[Literal["reviewer"]]:
    prompt = f"{state['question']}\nreviewer note: {state['note'] or 'none'}\nrevision: {state['revisions']}"
    out = analyst.invoke({"messages": [HumanMessage(prompt)]})
    tools_used = [m.name for m in out["messages"] if isinstance(m, ToolMessage)]
    return Command(goto="reviewer", update={"answer": out["messages"][-1].content, "revisions": state["revisions"] + 1,
                                            "trail": [f"analyst: used {', '.join(tools_used)}"]})


# --8<-- [start:reviewer]
def review(answer: str) -> str:
    """Rules a referee would apply: '' when the answer passes, else what to fix."""
    m = re.search(r"Half-life ([\d.]+) \+/- ([\d.]+) s", answer)
    if not m:
        return "add the one-sigma uncertainty and the unit (+/- ... s)"
    value, sigma = float(m.group(1)), float(m.group(2))
    ref = float(re.search(r"reference [\w-]+: ([\d.]+) s", answer).group(1))
    if decay.pull(value, sigma, ref) > 3:
        return "result is more than 3 sigma from the reference; check the background"
    return ""
# --8<-- [end:reviewer]

# --8<-- [start:handback]
def reviewer_node(state: Team) -> Command[Literal["analyst", "__end__"]]:
    problem = review(state["answer"])
    if problem and state["revisions"] < 3:                       # hand back, with a note
        return Command(goto="analyst",
                       update={"note": problem, "trail": [f"reviewer: REVISE ({problem})"]})
    verdict = "APPROVE" if not problem else "giving up after 3 tries"
    return Command(goto=END, update={"trail": [f"reviewer: {verdict}"]})
# --8<-- [end:handback]


graph = (StateGraph(Team).add_node("analyst", analyst_node).add_node("reviewer", reviewer_node)
         .add_edge(START, "analyst").compile())


def run(question="What is the half-life in ba137m_run1, and which isotope is it likely to be?") -> Team:
    return graph.invoke({"question": question, "answer": "", "note": "", "revisions": 0, "trail": []})


def main() -> None:
    out = run()
    for line in out["trail"]:
        print(" ", line)
    print("final answer:", out["answer"])


if __name__ == "__main__":
    main()
