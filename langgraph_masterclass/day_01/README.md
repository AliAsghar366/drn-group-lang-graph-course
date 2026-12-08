# Day 1 — Architecture & Foundations

**Prerequisites:** Python 3.11+, comfort with functions, dicts and type hints; no LLM experience needed.

## Objectives
- Explain the difference between a chain, a graph and an agent loop.
- Define graph state with a TypedDict and a Pydantic model and say when to use each.
- Build, compile, run, stream and visualise a StateGraph.
- Use MessagesState and add_messages to build a conversational graph.
- Read a compile-time error and fix it.

## Run it
```bash
cd langgraph_masterclass
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest day_01 -q                 # the tested labs
```

Run a lab: `python labs/<file>.py` (from inside the day folder). Expected output for every lab is in `expected_output/`.

## Labs
- `01_hello_graph.py`
- `02_state_schemas.py`
- `03_visualize.py`
- `04_conversation_agent.py`

## For students
- `exercises/` — starter files with `TODO`s (and tests that tell you when you're done).
- `notebooks/` — the same labs as runnable notebooks.

## For instructors
- `instructor/solutions/` — reference solutions. Don't hand out before the lab.

## Troubleshooting
- **ModuleNotFoundError: langgraph** — Activate the virtual environment and run pip install -r requirements.txt.
- **ValueError: Found edge ending at unknown node** — A node name in add_edge does not match any add_node name.
- **Python version error** — Use Python 3.11 or newer.

## Assignment
Extend the conversation graph with a profanity-filter node (exercise 1) and add a second node that appends a signature. Submit your code, the draw_mermaid() output, and three sentences on why returning a partial update matters.
