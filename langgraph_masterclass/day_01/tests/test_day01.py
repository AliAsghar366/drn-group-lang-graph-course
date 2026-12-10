import pathlib, importlib.util, pytest
from pydantic import ValidationError
from langchain_core.messages import HumanMessage
from common.lab_tests import output_tests

DAY = pathlib.Path(__file__).resolve().parents[1]
test_output_matches_expected = output_tests(DAY)

def load(rel):
    p = DAY / rel; spec = importlib.util.spec_from_file_location(p.stem.replace("-", "_") + "_m", p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

def test_hello_graph_state_flow():
    g = load("labs/01_hello_graph.py").graph
    out = g.invoke({"text": "  hi  ", "log": []})
    assert out == {"text": "HI!", "log": ["clean", "shout"]}

def test_reducer_appends_and_overwrites():
    g = load("labs/01_hello_graph.py").graph
    updates = [c["data"] for c in g.stream({"text": "x", "log": []}, stream_mode="updates", version="v2")]
    assert [list(u)[0] for u in updates] == ["clean", "shout"]

def test_pydantic_rejects_bad_input_but_typeddict_does_not_validate():
    m = load("labs/02_state_schemas.py")
    with pytest.raises(ValidationError):
        m.build(m.ModelState, m.next_year_model).invoke({"age": "banana"})
    with pytest.raises(TypeError):          # TypedDict: no validation; the node itself blows up
        m.build(m.TypedState, m.next_year).invoke({"age": "banana"})

def test_conversation_is_stateful_only_within_a_run():
    m = load("labs/04_conversation_agent.py")
    first = m.graph.invoke({"messages": [HumanMessage("Hi, my name is Ana")]})["messages"]
    assert [x.type for x in first] == ["human", "ai"]
    first.append(HumanMessage("What is my name?"))
    assert "Ana" in m.graph.invoke({"messages": first})["messages"][-1].content
    assert "don't know" in m.graph.invoke({"messages": [HumanMessage("What is my name?")]})["messages"][-1].content

def test_exercise_solution_filters_profanity():
    s = load("instructor/solutions/ex1_filter_node.py")
    out = s.graph.invoke({"messages": [HumanMessage("you are a darn fool")]})
    assert out["messages"][-1].content == "Please keep it polite."
    ok = s.graph.invoke({"messages": [HumanMessage("Hi, my name is Bo")]})
    assert "Bo" in ok["messages"][-1].content

def test_decay_pipeline_reports_a_rate_with_uncertainty():
    m = load("labs/05_decay_pipeline.py")
    out = m.graph.invoke(m.start())
    assert len(out["counts"]) == 60 and out["rate_err_cps"] > 0
    assert abs(out["rate_cps"] - 13.77) < 0.01 and "counts/s" in out["report"]

def test_decay_pipeline_nodes_return_partial_updates():
    m = load("labs/05_decay_pipeline.py")
    assert set(m.subtract_background({"counts": [40, 30], "background_cps": 3.0, "interval_s": 10.0})) == {"net"}

def test_outlier_solution_drops_only_the_glitch():
    s = load("instructor/solutions/ex2_outlier_filter.py"); lab = load("labs/05_decay_pipeline.py")
    from common import decay
    clean = s.graph.invoke(lab.start())
    glitch = s.graph.invoke(lab.start(decay.RUN1_GLITCH))
    assert clean["dropped"] == [] and glitch["dropped"] == [70.0]
    assert abs(glitch["rate_cps"] - clean["rate_cps"]) < 0.3
