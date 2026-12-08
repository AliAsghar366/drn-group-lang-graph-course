"""SOLUTION — approve with edits (reuses the lab-7 nodes)."""
import importlib.util, pathlib, sqlite3, tempfile
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt
spec = importlib.util.spec_from_file_location("lab7", pathlib.Path(__file__).resolve().parents[2] / "labs/07_approval_assistant.py")
lab7 = importlib.util.module_from_spec(spec); spec.loader.exec_module(lab7)

def approve(state) -> Command:
    a = state["action"]
    decision = interrupt({"needs_approval": f"{a['op']} {a['arg']}"})
    if not decision.get("approved"):
        return Command(goto="cancelled")
    return Command(goto="execute", update={"action": {**a, "arg": decision.get("arg", a["arg"])}})

def build():
    g = StateGraph(lab7.State)
    for fn in (lab7.classify, approve, lab7.execute, lab7.cancelled, lab7.refuse): g.add_node(fn.__name__, fn)
    g.add_edge(START, "classify").add_conditional_edges("classify", lab7.route, ["approve", "execute", "refuse"])
    g.add_edge("execute", END).add_edge("cancelled", END).add_edge("refuse", END)
    return g.compile(checkpointer=SqliteSaver(sqlite3.connect(":memory:", check_same_thread=False)))
