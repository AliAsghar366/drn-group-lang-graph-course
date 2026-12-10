import pathlib, importlib.util, warnings, pytest
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from common.lab_tests import output_tests

DAY = pathlib.Path(__file__).resolve().parents[1]
test_output_matches_expected = output_tests(DAY)

def load(rel):
    p = DAY / rel; spec = importlib.util.spec_from_file_location(p.stem + "_m", p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

def test_tool_schema_comes_from_signature_and_docstring():
    m = load("labs/01_tools.py")
    assert m.add.description == "Add two integers and return the sum."
    assert set(m.add.args_schema.model_json_schema()["properties"]) == {"a", "b"}
    assert m.add.invoke({"a": 2, "b": 3}) == 5

def test_manual_agent_loop_trace():
    m = load("labs/02_tool_loop_by_hand.py")
    from common import get_chat_model; from common.demo import tool_caller
    out = m.build(get_chat_model(responder=tool_caller("add", {"a": 2, "b": 3}, lambda t: f"= {t}"))).invoke({"messages": [HumanMessage("?")]})
    assert [x.type for x in out["messages"]] == ["human", "ai", "tool", "ai"] and out["messages"][-1].content == "= 5"

def test_tool_error_crashes_by_default_and_is_recoverable_when_handled():
    m = load("labs/02_tool_loop_by_hand.py")
    from common import get_chat_model; from common.demo import tool_caller
    mk = lambda flag: m.build(get_chat_model(responder=tool_caller("explode", {"reason": "x"})), flag)
    with pytest.raises(RuntimeError): mk(False).invoke({"messages": [HumanMessage("go")]})
    msgs = mk(True).invoke({"messages": [HumanMessage("go")]})["messages"]
    assert isinstance(msgs[2], ToolMessage) and "boom" in msgs[2].content

def test_create_agent_and_legacy_deprecation():
    out = load("labs/03_create_agent.py")
    assert out is not None
    from common.testing import run_script
    assert "deprecation warning: True" in run_script(DAY / "labs/03_create_agent.py")

def test_subgraph_patterns_and_streaming_namespace():
    m = load("labs/04_subgraph.py")
    assert m.parent_a.invoke({"text": "x"}) == {"text": "x!"}
    assert m.parent_b.invoke({"text": "a b"})["text"].endswith("(2 words)")
    depths = [len(c["ns"]) for c in m.parent_a.stream({"text": "x"}, stream_mode="updates", subgraphs=True, version="v2")]
    assert sorted(depths) == [0, 1]

def test_handoffs_complete_and_pingpong_is_capped():
    m = load("labs/05_handoffs_command.py")
    assert len(m.build().invoke({"topics": ["billing", "tech"], "hops": 0, "trail": []})["trail"]) == 2
    out = m.bad_build().invoke({"topics": [], "hops": 0, "trail": []}, {"recursion_limit": 50})
    assert "escalate" in out["trail"][-1]

def test_subagent_as_tool_hides_inner_messages():
    m = load("labs/06_supervisor_subagents.py")
    out = m.supervisor.invoke({"messages": [HumanMessage("x")]})
    assert [t.type for t in out["messages"]] == ["human", "ai", "tool", "ai"]

def test_research_team_revises_once_then_approves():
    m = load("labs/07_research_team.py"); out = m.run("q")
    assert out["revisions"] == 2 and out["review"] == "APPROVE"
    assert out["trail"][-1].startswith("supervisor: finish")
    assert m.reviewer_rule("only [n1]").startswith("REVISE")

def test_exercise_solution_catches_fake_citations():
    s = load("instructor/solutions/ex1_fact_checker.py")
    assert s.unknown_sources("ok [n1] bad [n9]") == ["n9"] and s.unknown_sources("ok [n1][n2]") == []


def test_command_routes_and_updates():
    g = load("labs/04a_command_basics.py").graph
    assert g.invoke({"amount": 1, "verdict": ""})["verdict"].endswith("approved automatically")
    assert g.invoke({"amount": 999, "verdict": ""})["verdict"].endswith("sent to a human")

def test_analyst_reviewer_hands_back_once_then_approves():
    m = load("labs/08_analyst_reviewer.py")
    out = m.run()
    assert out["revisions"] == 2 and out["trail"][-1] == "reviewer: APPROVE"
    assert "+/-" in out["answer"] and "Ba-137m" in out["answer"]

def test_decay_tools_have_schemas_from_signatures():
    m = load("labs/08_analyst_reviewer.py")
    assert set(m.fit_half_life.args_schema.model_json_schema()["properties"]) == {"dataset", "background_cps"}
    assert m.convert_units.invoke({"value": 120, "from_unit": "s", "to_unit": "min"}) == 2.0
    assert m.lookup_reference.invoke({"half_life_s": 150.0}).startswith("Ba-137m")

def test_reviewer_rules():
    m = load("labs/08_analyst_reviewer.py")
    assert "uncertainty" in m.review("Half-life 157.55 s; closest reference Ba-137m: 153.1 s.")
    assert m.review("Half-life 157.55 +/- 2.67 s; closest reference Ba-137m: 153.1 s.") == ""
    assert "3 sigma" in m.review("Half-life 190.0 +/- 2.0 s; closest reference Ba-137m: 153.1 s.")

def test_exercise_box_energy_tool():
    s = load("instructor/solutions/ex2_box_energy_tool.py")
    assert set(s.box_energy_ev.args_schema.model_json_schema()["properties"]) == {"n", "width_nm"}
    e1, e2 = s.box_energy_ev.invoke({"n": 1, "width_nm": 1.0}), s.box_energy_ev.invoke({"n": 2, "width_nm": 1.0})
    assert abs(e1 - 0.376) < 0.001 and s.review_levels(e1, e2) == ""
