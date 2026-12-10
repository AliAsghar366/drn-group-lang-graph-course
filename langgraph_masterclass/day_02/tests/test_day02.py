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

def test_decay_comparison_loops_until_precise_and_picks_background_model():
    m = load("labs/08_decay_model_comparison.py")
    from common import decay
    out = m.graph.invoke(m.start(*decay.read_csv(decay.RUN1)))
    assert out["rounds"] == 2 and len(out["fits"]) == 6                    # 3 models x 2 rounds via the reducer
    assert out["best"]["model"] == "background subtracted"
    assert out["best"]["sigma_s"] / out["best"]["half_life_s"] <= m.TARGET
    assert decay.pull(out["best"]["half_life_s"], out["best"]["sigma_s"], 153.1) < 2

def test_decay_comparison_routes_poor_data_away_from_fitting():
    m = load("labs/08_decay_model_comparison.py")
    from common import decay
    t, c = decay.read_csv(decay.RUN1)
    out = m.graph.invoke(m.start(t[:6], c[:6]))
    assert out["fits"] == [] and out["verdict"].startswith("too few")

def test_decay_comparison_survives_flaky_solver_with_retry():
    m = load("labs/08_decay_model_comparison.py")
    from common import decay
    m.CALLS["background subtracted"] = 0
    out = m.graph.invoke(m.start(*decay.read_csv(decay.RUN1)))
    assert sum(f["model"] == "background subtracted" for f in out["fits"]) == 2
    assert m.CALLS["background subtracted"] == 4                           # each round: one failure, one retry

def test_exercise_fourth_model_runs_in_every_round():
    s = load("instructor/solutions/ex2_fourth_model.py")
    from common import decay
    out = s.graph.invoke(s.lab.start(*decay.read_csv(decay.RUN1)))
    assert sum(f["model"] == "exp+background" for f in out["fits"]) == out["rounds"]
