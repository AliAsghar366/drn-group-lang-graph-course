"""SOLUTION — add a no-results branch to Lab 7 (wraps the lab graph with a new gate node)."""
import importlib.util, pathlib
from typing import Literal
from langgraph.graph import END, START, StateGraph
spec = importlib.util.spec_from_file_location("lab7", pathlib.Path(__file__).resolve().parents[2] / "labs/07_research_workflow.py")
lab7 = importlib.util.module_from_spec(spec); spec.loader.exec_module(lab7)

def search(job):                                    # unicorns: no results
    return {"findings": []} if "unicorn" in job["question"].lower() else lab7.search(job)

def synthesize(state):
    return lab7.synthesize(state) if state["findings"] else {"report": "No evidence found."}

def gate(state) -> Literal["plan", "__end__"]:
    return END if not state["findings"] and state["rounds"] >= 2 else lab7.quality_gate(state)

graph = (StateGraph(lab7.State).add_node("plan", lab7.plan).add_node("search", search).add_node("synthesize", synthesize)
         .add_edge(START, "plan").add_conditional_edges("plan", lab7.fan_out, ["search"])
         .add_edge("search", "synthesize").add_conditional_edges("synthesize", gate).compile())
