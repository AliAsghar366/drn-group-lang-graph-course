# Day 3 — Persistence, Memory & Human-in-the-Loop

**Prerequisites:** Days 1–2: graphs, reducers, Command.

## Objectives
- Persist graph state with a checkpointer keyed by thread_id.
- Inspect history and fork from a past checkpoint.
- Store cross-thread long-term memory with the Store and namespaces.
- Pause and resume with interrupt() and Command(resume=...).
- Explain the re-run rule and place side effects after interrupt().
- Recover a crashed run from the last checkpoint.

## Run it
```bash
cd langgraph_masterclass
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest day_03 -q                 # the tested labs
```

Run a lab: `python labs/<file>.py` (from inside the day folder). Expected output for every lab is in `expected_output/`.

## Labs
- `01_checkpointing.py`
- `02_threads_state_history.py`
- `03_sqlite_persistence.py`
- `04_long_term_store.py`
- `05_interrupt_approval.py`
- `06_crash_recovery.py`
- `07_approval_assistant.py`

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
Add an 'approve with edits' path to the approval assistant (exercise 1): the human may return edited text which is used instead. Write a test proving the side effect happens exactly once.
