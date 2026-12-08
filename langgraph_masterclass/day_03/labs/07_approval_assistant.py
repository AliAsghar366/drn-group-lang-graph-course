"""Day 3 · Lab 7 (main lab) — A persistent assistant that asks approval before sensitive operations.
Offline & deterministic.  Run: python 07_approval_assistant.py"""
import re, sqlite3, tempfile, pathlib
from typing_extensions import TypedDict
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

FILES = {"report.txt": "Q3 numbers", "notes.txt": "todo"}          # a tiny fake file system
BALANCE = {"acct": 1000}

class State(TypedDict):
    request: str
    action: dict
    result: str

# --8<-- [start:classify]
SENSITIVE = {"delete", "transfer"}

def classify(state: State) -> dict:
    m = re.match(r"(read|delete|transfer)\s+(\S+)", state["request"].lower())
    if not m: return {"action": {"op": "none"}}
    return {"action": {"op": m.group(1), "arg": m.group(2)}}

def route(state: State) -> str:
    op = state["action"]["op"]
    return "approve" if op in SENSITIVE else ("execute" if op != "none" else "refuse")
# --8<-- [end:classify]

# --8<-- [start:approve]
def approve(state: State) -> Command:
    a = state["action"]
    decision = interrupt({"needs_approval": f"{a['op']} {a['arg']}"})        # nothing has happened yet
    return Command(goto="execute" if decision else "cancelled")
# --8<-- [end:approve]

def execute(state: State) -> dict:
    op, arg = state["action"]["op"], state["action"]["arg"]
    if op == "read":     return {"result": FILES.get(arg, "not found")}
    if op == "delete":   FILES.pop(arg, None); return {"result": f"deleted {arg}"}
    if op == "transfer": BALANCE["acct"] -= int(arg); return {"result": f"transferred {arg}, balance {BALANCE['acct']}"}

def cancelled(state: State) -> dict: return {"result": "cancelled by human"}
def refuse(state: State) -> dict:    return {"result": "I can only read, delete or transfer."}

def build(db_path):
    g = StateGraph(State)
    for fn in (classify, approve, execute, cancelled, refuse): g.add_node(fn.__name__, fn)
    g.add_edge(START, "classify").add_conditional_edges("classify", route, ["approve", "execute", "refuse"])
    g.add_edge("execute", END).add_edge("cancelled", END).add_edge("refuse", END)
    return g.compile(checkpointer=SqliteSaver(sqlite3.connect(db_path, check_same_thread=False)))

def ask(graph, thread: str, request: str, decide=None) -> str:
    cfg = {"configurable": {"thread_id": thread}}
    out = graph.invoke({"request": request, "action": {}, "result": ""}, cfg, version="v2")
    if out.interrupts:
        print(f"   ⏸ paused: {out.interrupts[0].value['needs_approval']!r} -> human says {'YES' if decide else 'NO'}")
        out = graph.invoke(Command(resume=decide), cfg, version="v2")
    return out.value["result"]

def main() -> None:
    db = pathlib.Path(tempfile.mkdtemp()) / "assistant.db"
    graph = build(db)
    print("1.", ask(graph, "s1", "read report.txt"))
    print("2.", ask(graph, "s2", "delete report.txt", decide=True), "| files:", sorted(FILES))
    print("3.", ask(graph, "s3", "transfer 500", decide=False), "| balance:", BALANCE["acct"])
    print("4.", ask(graph, "s4", "dance"))
    cfg = {"configurable": {"thread_id": "s5"}}
    graph.invoke({"request": "delete notes.txt", "action": {}, "result": ""}, cfg)       # leave it paused...
    restarted = build(db)                                                                  # ...'restart' the app...
    print("5. after restart, thread s5 is waiting at:", restarted.get_state(cfg).next, "| files:", sorted(FILES))
    print("   resumed ->", restarted.invoke(Command(resume=True), cfg)["result"], "| files:", sorted(FILES))

if __name__ == "__main__":
    main()
