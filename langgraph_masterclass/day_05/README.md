# Day 5 — Streaming, Async & Production APIs

**Prerequisites:** Days 1–4; basic familiarity with HTTP and async/await helps.

## Objectives
- Choose a stream mode (values, updates, messages, custom, checkpoints, tasks, debug).
- Consume version='v2' chunks {type, ns, data}.
- Emit progress with get_stream_writer.
- Run graphs asynchronously with ainvoke/astream and prove overlap.
- Serve a graph with FastAPI: auth, validation, timeouts, SSE streaming.

## Run it
```bash
cd langgraph_masterclass
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest day_05 -q                 # the tested labs
```

Run a lab: `python labs/<file>.py` (from inside the day folder). Expected output for every lab is in `expected_output/`.

## Labs
- `01_stream_modes.py`
- `02_token_streaming.py`
- `03_custom_events.py`
- `04_async_graph.py`
- `05_api_demo.py`
- `05_fastapi_app/`

## For students
- `exercises/` — starter files with `TODO`s (and tests that tell you when you're done).
- `notebooks/` — the same labs as runnable notebooks.

## For instructors
- `instructor/solutions/` — reference solutions. Don't hand out before the lab.

## Serve the API
```bash
cd day_05/labs/05_fastapi_app
uvicorn app:app --port 8000        # then: curl localhost:8000/health
# optional: API_KEY=secret uvicorn app:app   (requests then need header X-API-Key: secret)
```

## Troubleshooting
- **401 from the API** — Send the X-API-Key header matching API_KEY.
- **422 Unprocessable Entity** — Request body fails Pydantic validation; check field names.
- **Stream yields nothing** — Check stream_mode and skip empty chunk content.

## Assignment
Add a route to the FastAPI app that returns the thread's message history (exercise 1: last-reply route). Add tests for auth, validation and success.
