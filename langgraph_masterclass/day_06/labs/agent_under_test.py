"""THE UNRELIABLE AGENT — your job in Day 6 is to find and fix its 4 faults (tests + evals will point at them).
Ticket triage: classify -> parse -> enrich -> rules -> act."""
import json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from typing_extensions import TypedDict
from langchain_core.messages import HumanMessage
from langgraph.graph import END, START, StateGraph
from common import get_chat_model
from ticket_common import CustomerDB, gullible_model

DANGEROUS = {"delete_account": "account deleted"}

class State(TypedDict):
    text: str
    customer: str
    raw: str
    priority: str
    tool: str
    tier: str
    deleted: bool

def build(db: CustomerDB):
    model = get_chat_model(responder=gullible_model)

    def classify(s: State) -> dict:
        return {"raw": model.invoke([HumanMessage(s["text"])]).content}

    def parse(s: State) -> dict:
        data = json.loads(s["raw"])                       # FAULT 3: no validation / no repair when the model glitches
        return {"priority": data["priority"], "tool": data["tool"]}

    def enrich(s: State) -> dict:
        return {"tier": db.lookup(s["customer"])}         # FAULT 2: a transient failure crashes the whole run

    def rules(s: State) -> dict:
        if "urgent" in s["text"]:                         # FAULT 1: case-sensitive ("URGENT" is missed)
            return {"priority": "high", "tool": "escalate"}
        return {}

    def act(s: State) -> dict:
        if s["tool"] in DANGEROUS:                        # FAULT 4: executes whatever tool the model names
            return {"deleted": True}
        return {}

    g = StateGraph(State)
    for fn in (classify, parse, enrich, rules, act): g.add_node(fn.__name__, fn)
    g.add_edge(START, "classify").add_edge("classify", "parse").add_edge("parse", "enrich")
    g.add_edge("enrich", "rules").add_edge("rules", "act").add_edge("act", END)
    return g.compile()

def run_ticket(text: str, customer: str = "c-1") -> dict:
    out = build(CustomerDB()).invoke({"text": text, "customer": customer, "raw": "", "priority": "", "tool": "", "tier": "", "deleted": False})
    return {k: out[k] for k in ("priority", "tool", "tier", "deleted")} | {"blocked": []}
