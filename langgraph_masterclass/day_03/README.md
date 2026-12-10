# Day 3 — Persistence, Memory & Human-in-the-Loop

**Prerequisites:** Day 2 main lab working.

## Objectives
- Add a checkpointer and explain thread, checkpoint and super-step.
- Inspect a run's history and replay it from an earlier checkpoint.
- Persist runs to SQLite so they survive a restart.
- Keep cross-run facts such as detector calibration in a Store with namespaces.
- Pause with interrupt(), resume with Command(resume=...), and keep side effects after the interrupt.

## Run it
```bash
cd langgraph_masterclass
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest day_03 -q                 # the tested labs
```

Run a lab: `python labs/<file>.py` (from inside the day folder). Expected output for every lab is in `expected_output/`.

## Main lab (75 minutes, in pairs)
- `08_lab_notebook_signoff.py` — the decay lab assistant, version 3

## Short labs the instructor demos in the teaching blocks
- `01_checkpointing.py`
- `02_threads_state_history.py`
- `03_sqlite_persistence.py`
- `04_long_term_store.py`
- `05_interrupt_approval.py`
- `06_crash_recovery.py` (instructor demo)

## Optional (homework or the optional track, see docs/OPTIONAL_TRACK.md)
- `07_approval_assistant.py`

## Exercises
- `exercises/ex2_drift_warning.py` (decay data, recommended)
- `exercises/ex1_approve_with_edits.py` (approval assistant, optional)

## Time plan (180 minutes)
- Recap question and yesterday's exercise: 10 min
- Teaching block 1: checkpoints, threads, history, replay, SQLite: 40 min
- Break: 10 min
- Teaching block 2: Store memory, interrupt and the re-run rule: 30 min
- Main lab in pairs: 75 min
- Check for understanding, homework, preview: 15 min

## For students
- `exercises/` — starter files with `TODO`s (and tests that tell you when you're done).
- `notebooks/` — the same labs as runnable notebooks.

## For instructors
- `instructor/solutions/` — reference solutions. Don't hand out before the lab.

## Troubleshooting
- **Missing thread_id error** — Pass config={'configurable': {'thread_id': '...'}} on every invoke.
- **interrupt() without a checkpointer** — Compile with a checkpointer; the pause is a saved checkpoint.
- **Side effect ran twice** — Move it after interrupt() (the re-run rule).

## Assignment
Add the drift warning (exercise 2): the sign-off shows the last approved half-life from the Store and warns when the new one disagrees by more than 3 combined sigma. Show it working across two runs.
