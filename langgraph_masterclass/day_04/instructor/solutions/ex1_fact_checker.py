"""SOLUTION — fact_checker specialist."""
import importlib.util, pathlib, re
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command
spec = importlib.util.spec_from_file_location("lab7", pathlib.Path(__file__).resolve().parents[2] / "labs/07_research_team.py")
lab7 = importlib.util.module_from_spec(spec); spec.loader.exec_module(lab7)

def unknown_sources(analysis: str) -> list[str]:
    return sorted({i for i in re.findall(r"\[(n\d+)\]", analysis) if i not in lab7.CORPUS})

def fact_checker(state) -> Command:
    bad = unknown_sources(state["analysis"])
    if bad:
        return Command(update={"review": f"REVISE: unknown source [{bad[0]}]", "trail": [f"fact_checker: unknown {bad}"]}, goto="supervisor")
    return Command(update={"trail": ["fact_checker: all citations exist"], "review": "CHECKED"}, goto="supervisor")

def supervisor(state) -> Command:
    if state["review"] == "CHECKED": return Command(goto="reviewer", update={"review": ""})
    return lab7.supervisor(state) if state["review"] or not state["analysis"] else Command(goto="fact_checker")
