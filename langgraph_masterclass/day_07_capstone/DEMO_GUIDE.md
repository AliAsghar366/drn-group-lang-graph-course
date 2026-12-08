# Demo guide (5 minutes)

1. **Frame (30 s).** "Ask a question → parallel retrieval from three real sources → analysis that must cite evidence → verification → QA loop → human approval."
2. **Happy path (90 s).** `python -m research_system.cli "What is retrieval-augmented generation?"` — point at the three parallel searches, the revise loop, the final report.
3. **Integrity (60 s).** Open the report: section 1 (verbatim evidence with URLs) vs section 2 (claims citing `[e1]`, marked grounded).
4. **Honest failure (45 s).** `python -m research_system.cli "What is LangGraph and how do agents use it?"` → `insufficient_evidence`; explain why that beats a hallucinated report.
5. **Human control (45 s).** Same question with `--reject`: nothing published, nothing saved to memory.
6. **Quality gate (45 s).** `python evals/run_evals.py` → score vs baseline.
7. **Your extension (60 s)** and **one limitation** you would fix next.

Tip: the order of the three "searching …" lines varies between runs — they run in parallel.
