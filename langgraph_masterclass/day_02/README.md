# Day 2 — Advanced Graph Construction & Control Flow

**Prerequisites:** Day 1 main lab working; outlier filter drawn or built.

## Objectives
- Route with conditional edges and a path map.
- Explain why parallel branches need a reducer, and read InvalidUpdateError.
- Fan out at run time with Send and join the results.
- Bound a loop with a stop condition and recursion_limit.
- Recover from a failing node with RetryPolicy and a fallback branch.

## Run it
```bash
cd langgraph_masterclass
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest day_02 -q                 # the tested labs
```

Run a lab: `python labs/<file>.py` (from inside the day folder). Expected output for every lab is in `expected_output/`.

## Main lab (75 minutes, in pairs)
- `08_decay_model_comparison.py` — the decay lab assistant, version 2

## Short labs the instructor demos in the teaching blocks
- `01_conditional_routing.py`
- `02_reducers.py`
- `04_send_parallel.py`
- `05_loops_termination.py`
- `06_error_handling.py`

## Optional (homework or the optional track, see docs/OPTIONAL_TRACK.md)
- `07_research_workflow.py`

## Exercises
- `exercises/ex2_fourth_model.py` (decay data, recommended)
- `exercises/ex1_no_results_branch.py` (research workflow, optional)

## Time plan (180 minutes)
- Recap question and yesterday's exercise: 10 min
- Teaching block 1: conditional edges, reducers and Send: 40 min
- Break: 10 min
- Teaching block 2: loops with an exit, retries and fallbacks: 30 min
- Main lab in pairs: 75 min
- Check for understanding, homework, preview: 15 min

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
Add the fitted-background model to the parallel fits (exercise 2). Report which model wins in each round and explain in two sentences why its uncertainty is too small.
