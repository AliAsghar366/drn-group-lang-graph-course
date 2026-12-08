"""Day 6 · Lab 6 — Structured output validation with a repair loop.  Run: python 06_retry_and_validation.py"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from typing import Literal
from pydantic import BaseModel, ValidationError
from typing_extensions import TypedDict
from langchain_core.messages import HumanMessage
from langgraph.graph import END, START, StateGraph
from common import get_chat_model

# --8<-- [start:schema]
class Verdict(BaseModel):
    label: Literal["spam", "ham"]
    confidence: float
# --8<-- [end:schema]

class State(TypedDict):
    raw: str
    verdict: Verdict | None
    attempts: int
    errors: list[str]

model = get_chat_model(responses=["I think it's spam!", '{"label": "spam", "confidence": "high"}', '{"label": "spam", "confidence": 0.93}'])

def ask(s: State) -> dict:
    hint = "" if not s["errors"] else f" (previous output was invalid: {s['errors'][-1]})"
    return {"raw": model.invoke([HumanMessage("Classify this email" + hint)]).content, "attempts": s["attempts"] + 1}

# --8<-- [start:validate]
def validate(s: State) -> dict:
    try:
        return {"verdict": Verdict.model_validate_json(s["raw"])}
    except ValidationError as e:
        return {"verdict": None, "errors": s["errors"] + [e.errors()[0]["type"]]}

def route(s: State) -> Literal["ask", "__end__"]:
    return END if s["verdict"] or s["attempts"] >= 3 else "ask"     # bounded repair loop
# --8<-- [end:validate]

graph = (StateGraph(State).add_node("ask", ask).add_node("validate", validate)
         .add_edge(START, "ask").add_edge("ask", "validate").add_conditional_edges("validate", route).compile())

def main() -> None:
    out = graph.invoke({"raw": "", "verdict": None, "attempts": 0, "errors": []})
    print("attempts:", out["attempts"], "| errors seen:", out["errors"])
    print("verdict :", out["verdict"])

if __name__ == "__main__":
    main()
