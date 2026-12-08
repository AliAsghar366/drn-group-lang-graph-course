# Day 2 — Advanced Graph Construction & Control Flow

**Prerequisites:** Day 1 completed: state, nodes, edges, compile.

## Objectives
- Route with conditional edges and a path map.
- Merge parallel writes with reducers and explain InvalidUpdateError.
- Use Command(update, goto) for combined update and routing.
- Fan out at run time with Send and combine with a reducer.
- Bound loops (recursion_limit) and handle failures with RetryPolicy and fallbacks.

## Run it
```bash
cd langgraph_masterclass
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest day_02 -q                 # the tested labs
```

Run a lab: `python labs/<file>.py` (from inside the day folder). Expected output for every lab is in `expected_output/`.

## Labs
- `01_conditional_routing.py`
- `02_reducers.py`
- `03_command_handoff.py`
- `04_send_parallel.py`
- `05_loops_termination.py`
- `06_error_handling.py`
- `07_research_workflow.py`

## For students
- `exercises/` — starter files with `TODO`s (and tests that tell you when you're done).
- `notebooks/` — the same labs as runnable notebooks.

## For instructors
- `instructor/solutions/` — reference solutions. Don't hand out before the lab.

## Troubleshooting
- **Router returns a label not in the path map** — Add the label to the path map or return a node name directly.
- **GraphRecursionError** — The router never reaches END; fix the exit condition, set recursion_limit explicitly.
- **Parallel branch results missing** — Check the key has a reducer such as operator.add.

## Assignment
Add a 'no results' branch to the research workflow (exercise 1) and write two tests: one for the router, one for the fallback path. Submit code and test output.
