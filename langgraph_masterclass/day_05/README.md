# Day 5 — Streaming, Async & Production APIs

**Prerequisites:** Day 4 main lab working. Async is new for most physics students: budget time for it.

## Objectives
- Choose a stream mode: values, updates, messages or custom.
- Emit progress from inside a node with get_stream_writer.
- Run graphs with ainvoke, astream and asyncio.gather, and show the runs overlap.
- Spot a blocking call inside an async node and fix it; explain why async does not speed up CPU-bound numpy work.
- Optional track: serve a graph with FastAPI and stream progress over HTTP.

## Run it
```bash
cd langgraph_masterclass
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest day_05 -q                 # the tested labs
```

Run a lab: `python labs/<file>.py` (from inside the day folder). Expected output for every lab is in `expected_output/`.

## Main lab (75 minutes, in pairs)
- `07_monte_carlo_sweep.py` — the decay lab assistant, version 5

## Short labs the instructor demos in the teaching blocks
- `01_stream_modes.py`
- `02_token_streaming.py`
- `03_custom_events.py`
- `04_async_graph.py`

## Optional (homework or the optional track, see docs/OPTIONAL_TRACK.md)
- `05_api_demo.py`
- `05_fastapi_app/` (optional track: web API)

## Exercises
- `exercises/ex1_last_reply_route.py` (optional track: web API)

## Time plan (180 minutes)
- Recap question and yesterday's exercise: 10 min
- Teaching block 1: stream modes and custom progress events: 40 min
- Break: 10 min
- Teaching block 2: async in plain words, gather, the blocking-call bug: 30 min
- Main lab in pairs: 75 min
- Check for understanding, homework, preview: 15 min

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
Run the sweep with source strengths 2 and 5 counts/s. Plot fitted against true half-life and explain in three sentences why the quick log-linear fit is biased at low counts.
