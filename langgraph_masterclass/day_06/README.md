# Day 6 — Testing, Evaluation, Reliability & Security

**Prerequisites:** Day 5 main lab working; the pytest idea from Day 0.

## Objectives
- Unit-test a single node and integration-test a whole graph with a scripted model.
- Build a small evaluation dataset with known answers and score the workflow on it.
- Gate changes with a stored baseline score (a regression test).
- Validate structured output (value, uncertainty, unit) with Pydantic and a bounded repair loop.
- Read a trace to find the node that went wrong.

## Run it
```bash
cd langgraph_masterclass
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest day_06 -q                 # the tested labs
```

Run a lab: `python labs/<file>.py` (from inside the day folder). Expected output for every lab is in `expected_output/`.

## Main lab (75 minutes, in pairs)
- `09_evaluate_decay_assistant.py` — the decay lab assistant, version 6

## Short labs the instructor demos in the teaching blocks
- `00_unreliable_agent.py`
- `02_unit_tests/`
- `03_integration_tests/`
- `04_eval_dataset.py`
- `05_regression.py`
- `06_retry_and_validation.py`
- `01_tracing.py`

## Optional (homework or the optional track, see docs/OPTIONAL_TRACK.md)
- `07_injection_defense.py` (optional track: security)
- `08_fix_the_agent.py`

## Exercises
- `exercises/ex1_blocked_evaluator.py` (support agent, optional)

## Time plan (180 minutes)
- Recap question and yesterday's exercise: 10 min
- Teaching block 1: the test pyramid, node and graph tests, evaluation: 40 min
- Break: 10 min
- Teaching block 2: regression gate, structured output, reading a trace: 30 min
- Main lab in pairs: 75 min
- Check for understanding, homework, preview: 15 min

## For students
- `exercises/` — starter files with `TODO`s (and tests that tell you when you're done).
- `notebooks/` — the same labs as runnable notebooks.

## For instructors
- `instructor/solutions/` — reference solutions. Don't hand out before the lab.

## Troubleshooting
- **Student tests fail on the starter agent** — Intentional: each failure points to a planted fault.
- **Eval score unchanged** — Check you edited agent_under_test.py (or AGENT_PATH).
- **LangSmith traces missing** — Set LANGSMITH_TRACING and LANGSMITH_API_KEY via environment (illustrative here; not tested offline).

## Assignment
Add three test cases to the decay evaluation set (a very weak source, a very long half-life, data in the wrong order) and one evaluator of your own. Show the gate result and justify any change to the baseline.
