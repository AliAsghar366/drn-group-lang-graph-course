"""Run the graph: stream progress, pause at the approval interrupt, resume with the human's decision."""
import sqlite3
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.store.memory import InMemoryStore
from langgraph.types import Command
from .graph import build_graph
from .state import initial_state

def make_app(db_path=":memory:", store=None, search_fn=None, **models):
    saver = SqliteSaver(sqlite3.connect(db_path, check_same_thread=False))
    return build_graph(saver, store if store is not None else InMemoryStore(), search_fn, **models)

def run(app, question, thread_id="run-1", user_id="student", decide=lambda preview: True, on_event=None, config_extra=None):
    """Returns the final state dict. `decide(interrupt_payload) -> bool|dict` is the human (CLI prompt, API call, test stub)."""
    cfg = {"configurable": {"thread_id": thread_id}, **(config_extra or {})}
    def drain(inp):
        for c in app.stream(inp, cfg, stream_mode=["custom", "updates"], version="v2"):
            if on_event: on_event(c)
    drain(initial_state(question, user_id))
    snap = app.get_state(cfg)
    if snap.next:                                              # paused at the human-approval interrupt
        payload = snap.tasks[0].interrupts[0].value
        drain(Command(resume=decide(payload)))
    return app.get_state(cfg).values
