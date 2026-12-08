# Testing the capstone

```bash
cd langgraph_masterclass/day_07_capstone
pytest tests -q          # 19 tests
python evals/run_evals.py
```

What the 19 tests cover: report structure and evidence provenance; evidence/analysis separation; the QA revise loop (once, and bounded when the analyst never improves); human rejection publishes nothing; one failing source does not kill the run; all sources failing gives `insufficient_evidence`; prompt injection in retrieved text is quarantined; per-user long-term memory; survival across a restart while waiting for approval; streaming progress events; garbage analyst output is contained; verifier rules; recorded fixtures are real source data; a missing fixture is a source failure, not a crash; the FastAPI flow (start, approve, reject); the eval suite and regression gate; and the CLI end to end.

Not covered (and why): live LLM quality (no credentials in the build environment) and live network retrieval (non-deterministic). Test those manually with `LLM_MODE=live` / `RESEARCH_SOURCES_MODE=live`.
