# Day 1 — Architecture & Foundations

**Prerequisites:** Day 0 pre-work done (setup check all OK, Python refresher, decay warm-up). No LLM experience needed.

## Objectives
- Explain the difference between a script, a chain and a graph, and why loops and branches need a graph.
- Define state with a TypedDict and say when a Pydantic model is worth the extra code.
- Write nodes that return partial updates, wire them with edges, compile and run.
- Draw the graph with draw_mermaid() and read a compile error.
- Use MessagesState for a two-turn conversation (append, don't overwrite).

## Run it
```bash
cd langgraph_masterclass
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest day_01 -q                 # the tested labs
```

Run a lab: `python labs/<file>.py` (from inside the day folder). Expected output for every lab is in `expected_output/`.

## Main lab (75 minutes, in pairs)
- `05_decay_pipeline.py` — the decay lab assistant, version 1

## Short labs the instructor demos in the teaching blocks
- `01_hello_graph.py`
- `02_state_schemas.py`
- `03_visualize.py`
- `04_conversation_agent.py`

## Exercises
- `exercises/ex2_outlier_filter.py` (decay data, recommended)
- `exercises/ex1_filter_node.py` (chat, optional)

## Time plan (180 minutes)
- Recap question and yesterday's exercise: 10 min
- Teaching block 1: what an agent is, state, nodes and edges: 40 min
- Break: 10 min
- Teaching block 2: compile, draw, debug, messages: 30 min
- Main lab in pairs: 75 min
- Check for understanding, homework, preview: 15 min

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
Add the outlier_filter node to the decay pipeline (exercise 2), run it on common/data/ba137m_glitch.csv, and submit the drawn graph plus one sentence on why the filter uses a median.
