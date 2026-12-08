import operator
from typing import Annotated
from typing_extensions import TypedDict

# --8<-- [start:state]
class State(TypedDict):
    question: str
    user_id: str
    prior: list[str]                                   # long-term memory recalled for this user
    plan: dict
    raw_evidence: Annotated[list[dict], operator.add]  # written by parallel retrieval workers -> reducer
    errors: Annotated[list[str], operator.add]         # per-source failures are DATA, not crashes
    evidence: list[dict]                               # RETRIEVED, de-duplicated, id'd (origin="retrieved")
    claims: list[dict]                                 # MODEL-authored (never evidence)
    verified: list[dict]
    qa: str
    revisions: int
    report: str
    final: str
    status: str                                        # approved | rejected | insufficient_evidence
    trail: Annotated[list[str], operator.add]
# --8<-- [end:state]

def initial_state(question: str, user_id: str = "student") -> State:
    return {"question": question, "user_id": user_id, "prior": [], "plan": {}, "raw_evidence": [], "errors": [], "evidence": [],
            "claims": [], "verified": [], "qa": "", "revisions": 0, "report": "", "final": "", "status": "", "trail": []}
