# Day 7 — Capstone: Autonomous AI Research & Intelligence System

**Prerequisites:** Days 1 to 6; teams of two or three formed at the end of Day 6.

## Objectives
- Read and explain a complete multi-stage LangGraph system.
- Keep retrieved evidence, computed results and analysis apart, with every claim citing its source.
- Combine at least four ideas from the week: routing, parallel work, memory, tools, approval, tests.
- Show the system working, failing safely and passing its evaluation gate.
- Defend design choices and name a real limitation.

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

## Capstone options
1. **Decay identifier** (starter: `science_option/decay_identifier.py`, run `python -m science_option.decay_identifier`): fit a counts file, identify the isotope from reference evidence, get human approval.
2. **Literature plus calculation:** add a calculation tool (for example `common.decay.particle_in_box_energy_ev`) to the reference system so the report has a computed section next to retrieved evidence and analysis.
3. **Extend the reference system:** a new source or a new evaluator, as in `content/docs_capstone_assessment.md`.

Option 1 cites a local reference table. For a literature source, record arXiv or Crossref fixtures for your isotopes first (`record_fixtures.py`, needs network): the shipped fixtures cover three AI questions only.

## Troubleshooting
- **insufficient_evidence for my question** — No recorded fixtures exist for it. Use a dataset question or set RESEARCH_SOURCES_MODE=live (needs network).
- **ModuleNotFoundError: common** — Run from day_07_capstone; research_system adds the parent folder to sys.path.
- **Wikipedia 429 in live mode** — Slow down; the client retries with backoff.

## Assignment
Capstone: pick option 1 (decay identifier), 2 (literature plus calculation) or 3 (extend the reference system). Add at least three meaningful tests, keep the gates green, and give a 5-minute demo.
