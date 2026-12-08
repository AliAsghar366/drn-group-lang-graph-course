# Capstone architecture — Autonomous AI Research & Intelligence System

```
START → recall → plan ─┬→ retrieve(wikipedia ×q) ─┐
                       ├→ retrieve(arxiv ×q)     ─┼→ collect ─┬→ analyse → verify → qa ─┬→ draft → approval ─┬→ finalize → END
                       └→ retrieve(crossref ×q)  ─┘           │             ↑            │ (REVISE, ≤ MAX_REVISIONS)  └→ rejected → END
                                                              └→ insufficient → END      └──────────┘
```

| Node | Job | Course idea |
|---|---|---|
| `recall` | load earlier topics for this user from the Store | Day 3 long-term memory |
| `plan` | planner model returns a `Plan` (validated by Pydantic; default plan if invalid) | Day 4 agents, Day 6 validation |
| `fan_out` + `retrieve` | one `Send` per source × query; failures become data in `errors` | Day 2 Send, error isolation |
| `collect` | de-duplicate by URL, assign ids `e1…`, flag suspicious text | Day 6 injection defence |
| `analyse` | analyst model returns claims citing evidence ids; bounded repair loop | Day 6 repair loop |
| `verify` | heuristic grounding: valid ids + word overlap with the cited quote | Day 6 evaluation |
| `qa` / `after_qa` | APPROVE or REVISE; loop at most `MAX_REVISIONS = 2` | Day 2 loops |
| `draft` | render the four-section report | — |
| `approval` | `interrupt()` with a preview; `Command(goto=...)` on the decision | Day 3 human-in-the-loop |
| `finalize` | save the topic to the Store, mark approved | Day 3 memory |

## The integrity rule
**Evidence** is created only in `retrieval.py`, by tools that fetched it (`origin="retrieved"`, verbatim `quote`, `url`, `retrieved_at`).
**Claims** are model-authored and must cite evidence ids. The report keeps them in separate sections and marks each claim grounded or not.

## Sources and modes
`RESEARCH_SOURCES_MODE=fixtures` (default) replays *recorded real responses* from Wikipedia, arXiv and Crossref (`fixtures/`), so tests are deterministic.
`live` calls the real APIs (network required, retried with backoff, polite User-Agent). Everything after the fetch is identical in both modes.

## Known limits (be honest in your demo)
- The verifier is a lexical-overlap heuristic, not proof of truth.
- The offline analyst/planner are scripted stand-ins; evaluating a live LLM was not part of the automated tests.
- Only three recorded questions have fixtures; other questions end in `insufficient_evidence` unless run in live mode.
