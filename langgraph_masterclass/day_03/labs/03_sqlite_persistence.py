"""Day 3 · Lab 3 — Persist to disk with SqliteSaver (survives a 'restart').  Run: python 03_sqlite_persistence.py"""
import sqlite3, tempfile, pathlib, operator
from typing import Annotated
from typing_extensions import TypedDict
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph

class State(TypedDict):
    visits: Annotated[int, operator.add]

def visit(s): return {"visits": 1}

def build(db_path):
    # --8<-- [start:sqlite]
    conn = sqlite3.connect(db_path, check_same_thread=False)
    saver = SqliteSaver(conn)                                   # checkpoints go to a file, not RAM
    graph = (StateGraph(State).add_node("visit", visit).add_edge(START, "visit").add_edge("visit", END)
             .compile(checkpointer=saver))
    # --8<-- [end:sqlite]
    return graph, conn

def main() -> None:
    db = pathlib.Path(tempfile.mkdtemp()) / "checkpoints.db"
    cfg = {"configurable": {"thread_id": "customer-7"}}
    g1, c1 = build(db)
    g1.invoke({"visits": 0}, cfg); g1.invoke({"visits": 0}, cfg)
    print("process 1 sees visits =", g1.get_state(cfg).values["visits"]); c1.close()
    g2, c2 = build(db)                                          # a brand-new graph + connection = a restart
    print("process 2 sees visits =", g2.get_state(cfg).values["visits"])
    g2.invoke({"visits": 0}, cfg)
    print("after one more run    =", g2.get_state(cfg).values["visits"]); c2.close()

if __name__ == "__main__":
    main()
