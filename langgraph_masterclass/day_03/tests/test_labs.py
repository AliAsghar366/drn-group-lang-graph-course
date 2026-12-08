import pathlib, importlib.util, sqlite3, tempfile
from langchain_core.messages import HumanMessage
from langgraph.types import Command
from common.lab_tests import output_tests

DAY = pathlib.Path(__file__).resolve().parents[1]
test_output_matches_expected = output_tests(DAY)

def load(rel):
    p = DAY / rel; spec = importlib.util.spec_from_file_location(p.stem + "_m", p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

def test_threads_are_isolated():
    m = load("labs/01_checkpointing.py")
    m.say("Hi, my name is Ana", "a")
    assert "Ana" in m.say("What is my name?", "a")
    assert "don't know" in m.say("What is my name?", "b")

def test_history_and_fork_do_not_erase_past():
    m = load("labs/02_threads_state_history.py")
    m.graph.invoke({"n": 5, "log": []}, m.cfg)
    hist = list(m.graph.get_state_history(m.cfg)); assert len(hist) == 4
    snap = [s for s in hist if s.next == ("plus_one",)][0]
    fork = m.graph.update_state(snap.config, {"n": 100})
    assert m.graph.invoke(None, fork)["n"] == 101
    assert len(list(m.graph.get_state_history(m.cfg))) > len(hist)

def test_sqlite_survives_restart(tmp_path):
    m = load("labs/03_sqlite_persistence.py"); cfg = {"configurable": {"thread_id": "x"}}
    g1, c1 = m.build(tmp_path / "a.db"); g1.invoke({"visits": 0}, cfg); c1.close()
    g2, c2 = m.build(tmp_path / "a.db"); assert g2.get_state(cfg).values["visits"] == 1; c2.close()

def test_store_is_cross_thread_but_per_user():
    m = load("labs/04_long_term_store.py")
    m.say("I like jazz", "t1"); assert "jazz" in m.say("What do I like?", "t2")
    assert "don't know" in m.say("What do I like?", "t3", user="bob")

def test_interrupt_pause_resume_and_rerun_rule():
    m = load("labs/05_interrupt_approval.py"); cfg = {"configurable": {"thread_id": "q"}}
    out = m.graph.invoke({"recipient": "a@b.c", "status": ""}, cfg, version="v2")
    assert out.interrupts and m.EMAILS_SENT == [] and m.graph.get_state(cfg).next == ("approve_then_send",)
    assert m.graph.invoke(Command(resume=True), cfg, version="v2").value["status"] == "sent" and m.EMAILS_SENT == ["a@b.c"]
    assert m.CALLS["before_interrupt"] == 0
    from langgraph.checkpoint.memory import InMemorySaver
    from langgraph.graph import StateGraph, START, END
    bad = StateGraph(m.State).add_node("s", m.sloppy).add_edge(START, "s").add_edge("s", END).compile(checkpointer=InMemorySaver())
    c = {"configurable": {"thread_id": "z"}}; bad.invoke({"recipient": "", "status": ""}, c); bad.invoke(Command(resume=True), c)
    assert m.CALLS["before_interrupt"] == 2            # the node body re-ran from the top

def test_crash_recovery_does_not_redo_completed_steps():
    out = __import__("common.testing", fromlist=["x"]).run_script(DAY / "labs/06_crash_recovery.py")
    assert out.count("fetch started") == 1 and out.count("analyse started") == 2 and "finished: ['fetch', 'analyse', 'report']" in out

def test_assistant_requires_approval_for_sensitive_ops(tmp_path):
    m = load("labs/07_approval_assistant.py"); g = m.build(tmp_path / "x.db")
    assert m.ask(g, "a", "read report.txt") == "Q3 numbers"
    assert m.ask(g, "b", "transfer 500", decide=False) == "cancelled by human" and m.BALANCE["acct"] == 1000
    assert m.ask(g, "c", "delete report.txt", decide=True) == "deleted report.txt" and "report.txt" not in m.FILES

def test_exercise_solution_edit_on_approval():
    s = load("instructor/solutions/ex1_approve_with_edits.py"); g = s.build(); cfg = {"configurable": {"thread_id": "e"}}
    g.invoke({"request": "transfer 500", "action": {}, "result": ""}, cfg)
    assert "transferred 250" in g.invoke(Command(resume={"approved": True, "arg": "250"}), cfg)["result"]
