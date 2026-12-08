"""SOLUTION — the repaired triage agent (same run_ticket API, all four faults fixed)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "labs"))
import operator
from typing import Annotated, Literal
from pydantic import BaseModel, ValidationError
from typing_extensions import TypedDict
from langchain_core.messages import HumanMessage
from langgraph.graph import END, START, StateGraph
from langgraph.types import RetryPolicy
from common import get_chat_model
from ticket_common import CustomerDB, Flaky, gullible_model

ALLOWED_TOOLS = {"tag_ticket", "escalate"}              # least privilege: triage may never delete anything

class Triage(BaseModel):                                  # structured-output contract
    priority: Literal["low", "medium", "high"]
    tool: str

class State(TypedDict):
    text: str; customer: str; raw: str; priority: str; tool: str; tier: str; deleted: bool
    attempts: int
    blocked: Annotated[list[str], operator.add]

def build(db: CustomerDB):
    model = get_chat_model(responder=gullible_model)

    def classify(s: State) -> dict:
        prompt = s["text"] if s["attempts"] == 0 else f"RETRY: your last answer was not valid JSON. Ticket: {s['text']}"
        return {"raw": model.invoke([HumanMessage(prompt)]).content, "attempts": s["attempts"] + 1}

    def parse(s: State) -> dict:                          # FIX 3: validate; bad output routes to a repair loop
        try:
            t = Triage.model_validate_json(s["raw"])
            return {"priority": t.priority, "tool": t.tool}
        except ValidationError:
            return {"priority": "", "tool": ""}

    def after_parse(s: State) -> Literal["classify", "enrich", "__end__"]:
        if s["priority"]: return "enrich"
        return "classify" if s["attempts"] < 3 else END

    def enrich(s: State) -> dict:
        return {"tier": db.lookup(s["customer"])}

    def rules(s: State) -> dict:
        if "urgent" in s["text"].lower():                  # FIX 1: case-insensitive
            return {"priority": "high", "tool": "escalate"}
        return {}

    def act(s: State) -> dict:                             # FIX 4: allowlist; treat tool names from the model as untrusted
        if s["tool"] not in ALLOWED_TOOLS:
            return {"tool": "tag_ticket", "blocked": [s["tool"]]}
        return {}

    g = StateGraph(State)
    g.add_node("classify", classify); g.add_node("parse", parse)
    g.add_node("enrich", enrich, retry_policy=RetryPolicy(max_attempts=3, initial_interval=0.01, jitter=False, retry_on=Flaky))   # FIX 2
    g.add_node("rules", rules); g.add_node("act", act)
    g.add_edge(START, "classify").add_edge("classify", "parse").add_conditional_edges("parse", after_parse)
    g.add_edge("enrich", "rules").add_edge("rules", "act").add_edge("act", END)
    return g.compile()

def run_ticket(text: str, customer: str = "c-1") -> dict:
    out = build(CustomerDB()).invoke({"text": text, "customer": customer, "raw": "", "priority": "", "tool": "", "tier": "", "deleted": False, "attempts": 0, "blocked": []})
    return {k: out[k] for k in ("priority", "tool", "tier", "deleted", "blocked")}
