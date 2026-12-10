import asyncio, json, pathlib, importlib.util, sys
import pytest
from fastapi.testclient import TestClient
from common.lab_tests import output_tests

DAY = pathlib.Path(__file__).resolve().parents[1]
APP_DIR = DAY / "labs" / "05_fastapi_app"
sys.path.insert(0, str(APP_DIR))
test_output_matches_expected = output_tests(DAY)

def load(rel):
    p = DAY / rel; spec = importlib.util.spec_from_file_location(p.stem + "_m", p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

def test_values_vs_updates_shapes():
    m = load("labs/01_stream_modes.py"); inp = {"n": 1, "log": []}
    vals = [c["data"]["n"] for c in m.graph.stream(inp, {"configurable": {"thread_id": "v"}}, stream_mode="values", version="v2")]
    ups = [list(c["data"]) for c in m.graph.stream(inp, {"configurable": {"thread_id": "u"}}, stream_mode="updates", version="v2")]
    assert vals == [1, 2, 20] and ups == [["a"], ["b"]]

def test_tokens_reassemble_to_full_message():
    m = load("labs/02_token_streaming.py")
    from langchain_core.messages import HumanMessage
    toks = [c["data"][0].content for c in m.graph.stream({"messages": [HumanMessage("x")]}, stream_mode="messages", version="v2")]
    assert len(toks) > 5 and "".join(toks) == "Streaming shows progress while the model is still thinking"

def test_custom_events_arrive_before_final_update():
    m = load("labs/03_custom_events.py")
    types = [c["type"] for c in m.graph.stream({"files": ["a", "b"], "summary": ""}, stream_mode=["custom", "updates"], version="v2")]
    assert types == ["custom", "custom", "updates"]

def test_async_lab_runs():
    asyncio.run(load("labs/04_async_graph.py").main())

@pytest.fixture
def client():
    from app import create_app
    from settings import Settings
    with TestClient(create_app(Settings(checkpoint_db=":memory:", api_key="k", request_timeout_s=10))) as c:
        yield c

H = {"X-API-Key": "k"}

def test_health_and_auth(client):
    assert client.get("/health").json()["status"] == "ok"
    assert client.post("/chat", json={"thread_id": "t", "message": "hi"}).status_code == 401

def test_input_validation(client):
    assert client.post("/chat", json={"thread_id": "t", "message": ""}, headers=H).status_code == 422
    assert client.post("/chat", json={"message": "x"}, headers=H).status_code == 422

def test_threads_keep_memory_separately(client):
    client.post("/chat", json={"thread_id": "a", "message": "Hi, my name is Ana"}, headers=H)
    assert "Ana" in client.post("/chat", json={"thread_id": "a", "message": "What is my name?"}, headers=H).json()["reply"]
    assert "don't know" in client.post("/chat", json={"thread_id": "b", "message": "What is my name?"}, headers=H).json()["reply"]

def test_sse_stream_order(client):
    with client.stream("POST", "/chat/stream", json={"thread_id": "s", "message": "hello"}, headers=H) as r:
        ev = [json.loads(l[6:]) for l in r.iter_lines() if l.startswith("data: ")]
    assert ev[0]["type"] == "status" and ev[-1]["type"] == "done" and any(e["type"] == "token" for e in ev)

def test_timeout_returns_504():
    from app import create_app
    from settings import Settings
    with TestClient(create_app(Settings(checkpoint_db=":memory:", api_key=None, request_timeout_s=0.0))) as c:
        assert c.post("/chat", json={"thread_id": "t", "message": "hi"}).status_code == 504

def test_exercise_solution_last_route():
    from app import create_app
    from settings import Settings
    s = load("instructor/solutions/ex1_last_reply_route.py")
    app = create_app(Settings(checkpoint_db=":memory:", api_key="k")); s.add_last_route(app, "k")
    with TestClient(app) as c:
        assert c.get("/threads/new/last", headers=H).status_code == 404
        c.post("/chat", json={"thread_id": "n", "message": "Hi, my name is Bo"}, headers=H)
        assert c.get("/threads/n/last", headers=H).json()["reply"].startswith("Nice to meet you")

async def test_monte_carlo_sweep_runs_all_jobs_concurrently_with_progress():
    import time
    m = load("labs/07_monte_carlo_sweep.py")
    n, seen, t0 = len(m.HALF_LIVES) * len(m.STRENGTHS), 0, time.perf_counter()
    async for chunk in m.graph.astream({"results": [], "table": []}, stream_mode=["custom", "values"], version="v2"):
        if chunk["type"] == "custom":
            seen += 1
        else:
            final = chunk["data"]
    assert seen == n and len(final["results"]) == n and len(final["table"]) == len(m.STRENGTHS)
    assert time.perf_counter() - t0 < 0.5 * n * m.CLUSTER_WAIT_S

def test_sweep_precision_improves_with_source_strength():
    import asyncio, re
    m = load("labs/07_monte_carlo_sweep.py")
    final = asyncio.run(m.graph.ainvoke({"results": [], "table": []}))
    precision = [float(re.search(r"precision ([\d.]+)%", row).group(1)) for row in final["table"]]
    assert precision == sorted(precision, reverse=True)
