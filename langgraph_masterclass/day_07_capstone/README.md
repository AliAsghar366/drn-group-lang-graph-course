# Day 7 — Capstone: Autonomous AI Research & Intelligence System

**Prerequisites:** Days 1–6.

## Objectives
- Read and explain a complete multi-stage LangGraph system.
- Keep retrieved evidence separate from model-generated analysis.
- Run, evaluate and gate the system offline using recorded real source responses.
- Extend the system with a new source or evaluator and test it.
- Demonstrate and defend design decisions, including security and limitations.

## Run it
```bash
cd langgraph_masterclass
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest day_07_capstone -q                 # the tested labs
```

```bash
cd langgraph_masterclass/day_07_capstone
python -m research_system.cli "What is retrieval-augmented generation?"      # approves automatically
python -m research_system.cli "What is prompt injection in language models?" --reject
python evals/run_evals.py                                                      # eval + regression gate
pytest tests -q
```

Questions without recorded fixtures stop with `insufficient_evidence` (by design). Set `RESEARCH_SOURCES_MODE=live` to query the real Wikipedia, arXiv and Crossref APIs (needs network; not part of the automated tests).

See `ARCHITECTURE.md`, `DEMO_GUIDE.md` and `TESTING.md`.

## Troubleshooting
- **insufficient_evidence for my question** — No recorded fixtures exist for it. Use a dataset question or set RESEARCH_SOURCES_MODE=live (needs network).
- **ModuleNotFoundError: common** — Run from day_07_capstone; research_system adds the parent folder to sys.path.
- **Wikipedia 429 in live mode** — Slow down; the client retries with backoff.

## Assignment
Capstone project: extend the system with one new retrieval source OR one new evaluator, add tests, keep the gate green, and present a 5-minute demo.
