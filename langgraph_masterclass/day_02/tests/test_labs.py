import pathlib, importlib.util, pytest
from langgraph.errors import GraphRecursionError, InvalidUpdateError
from common.lab_tests import output_tests

DAY = pathlib.Path(__file__).resolve().parents[1]
test_output_matches_expected = output_tests(DAY)

def load(rel):
    p = DAY / rel; spec = importlib.util.spec_from_file_location(p.stem + "_m", p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

@pytest.mark.parametrize("text,node", [("Why?", "answer_question"), ("/x", "run_command"), ("hello", "small_talk")])
def test_router_paths(text, node):
    assert load("labs/01_conditional_routing.py").route({"text": text, "answer": ""}) == node

def test_reducer_requirement_and_custom_reducer():
    m = load("labs/02_reducers.py")
    with pytest.raises(InvalidUpdateError): m.build(m.Plain).invoke({"notes": []})
    assert sorted(m.build(m.Unique).invoke({"notes": []})["notes"]) == ["alpha", "beta", "shared"]

def test_command_routes_and_updates():
    g = load("labs/03_command_handoff.py").graph
    assert g.invoke({"amount": 1, "verdict": ""})["verdict"].endswith("approved automatically")
    assert g.invoke({"amount": 999, "verdict": ""})["verdict"].endswith("sent to a human")

def test_send_fanout_size_is_dynamic():
    g = load("labs/04_send_parallel.py").graph
    for n in (1, 4, 7):
        assert len(g.invoke({"topics": [str(i) * (i + 1) for i in range(n)], "summaries": [], "report": ""})["summaries"]) == n

def test_loop_terminates_and_runaway_is_stopped():
    m = load("labs/05_loops_termination.py")
    assert m.loop.invoke({"draft": "", "rounds": 0})["rounds"] == 3
    with pytest.raises(GraphRecursionError): m.runaway.invoke({"draft": "", "rounds": 0}, {"recursion_limit": 5})

def test_retry_succeeds_then_gives_up():
    m = load("labs/06_error_handling.py")
    ok = m.Service(2); assert m.make_retrying(ok).invoke({"result": "", "error": ""})["result"].startswith("ok") and ok.calls == 3
    bad = m.Service(9)
    with pytest.raises(m.Flaky): m.make_retrying(bad).invoke({"result": "", "error": ""})
    assert bad.calls == 3

def test_research_workflow_routes_and_loops():
    m = load("labs/07_research_workflow.py")
    simple = m.run("What is a graph agent?")
    assert simple["rounds"] == 2 and simple["sources"] == ["web", "papers", "news"]      # gate forced a retry
    rich = m.run("latest research on agents")
    assert rich["rounds"] == 1 and set(rich["sources"]) == {"web", "papers", "news"}
    assert rich["report"].count("[") == 3

def test_exercise_solution_no_results():
    s = load("instructor/solutions/ex1_no_results_branch.py")
    out = s.graph.invoke({"question": "unicorn farms", "sources": [], "findings": [], "rounds": 0, "report": ""})
    assert out["report"] == "No evidence found."
