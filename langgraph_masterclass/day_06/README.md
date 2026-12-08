# Day 6 — Testing, Evaluation, Reliability & Security

**Prerequisites:** Days 1–5.

## Objectives
- Trace runs with a local collector and know how LangSmith is enabled.
- Unit-test single nodes and integration-test whole graphs with a scripted model.
- Build an eval dataset with evaluators and compute a score.
- Apply a regression gate against a baseline.
- Validate and repair structured model output with a bounded loop.
- Apply least privilege and approval against prompt injection.

## Run it
```bash
cd langgraph_masterclass
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest day_06 -q                 # the tested labs
```

Run a lab: `python labs/<file>.py` (from inside the day folder). Expected output for every lab is in `expected_output/`.

## Labs
- `00_unreliable_agent.py`
- `01_tracing.py`
- `02_unit_tests/`
- `03_integration_tests/`
- `04_eval_dataset.py`
- `05_regression.py`
- `06_retry_and_validation.py`
- `07_injection_defense.py`
- `08_fix_the_agent.py`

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
Write a new evaluator (exercise 1: blocked_evaluator) that checks dangerous tools are blocked and raise the dataset by two cases. Show the gate still passes.
