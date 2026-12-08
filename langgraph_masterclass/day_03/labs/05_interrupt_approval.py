"""Day 3 · Lab 5 — interrupt(): pause for a human, then resume.  Run: python 05_interrupt_approval.py"""
from typing_extensions import TypedDict
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

EMAILS_SENT: list[str] = []          # stands in for a real side effect

class State(TypedDict):
    recipient: str
    status: str

# --8<-- [start:node]
def approve_then_send(state: State) -> dict:
    ok = interrupt({"question": f"Send the report to {state['recipient']}?"})   # PAUSE here
    if not ok:
        return {"status": "cancelled"}
    EMAILS_SENT.append(state["recipient"])                                      # side effect AFTER approval
    return {"status": "sent"}
# --8<-- [end:node]

graph = (StateGraph(State).add_node("approve_then_send", approve_then_send)
         .add_edge(START, "approve_then_send").add_edge("approve_then_send", END)
         .compile(checkpointer=InMemorySaver()))

# --8<-- [start:broken]
CALLS = {"before_interrupt": 0}
def sloppy(state: State) -> dict:
    CALLS["before_interrupt"] += 1            # BUG: a side effect BEFORE interrupt()
    ok = interrupt("really?")
    return {"status": "sent" if ok else "cancelled"}
# --8<-- [end:broken]

def main() -> None:
    cfg = {"configurable": {"thread_id": "t1"}}
    # --8<-- [start:drive]
    first = graph.invoke({"recipient": "boss@example.com", "status": "new"}, cfg, version="v2")
    print("paused with :", first.interrupts[0].value)
    print("next node   :", graph.get_state(cfg).next, "| emails sent so far:", EMAILS_SENT)
    final = graph.invoke(Command(resume=True), cfg, version="v2")               # the human says yes
    # --8<-- [end:drive]
    print("resumed     :", final.value["status"], "| emails sent:", EMAILS_SENT)
    cfg2 = {"configurable": {"thread_id": "t2"}}
    graph.invoke({"recipient": "x@example.com", "status": "new"}, cfg2, version="v2")
    print("rejected    :", graph.invoke(Command(resume=False), cfg2, version="v2").value["status"], "| emails sent:", EMAILS_SENT)
    bad = (StateGraph(State).add_node("sloppy", sloppy).add_edge(START, "sloppy").add_edge("sloppy", END)
           .compile(checkpointer=InMemorySaver()))
    c3 = {"configurable": {"thread_id": "t3"}}
    bad.invoke({"recipient": "", "status": ""}, c3); bad.invoke(Command(resume=True), c3)
    print("re-run rule : side effect before interrupt ran", CALLS["before_interrupt"], "times (should be 1!)")

if __name__ == "__main__":
    main()
