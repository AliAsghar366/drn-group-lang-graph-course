# Phase 1 — Dependencies, Implementation Requirements & Build Plan

## 1. Toolchain (smoke-tested 2026-12-08 in this environment)

| Need | Tool | Status |
|---|---|---|
| Editable `.pptx` with native text, colour-coded code, embedded images, speaker notes | `python-pptx 1.0.2` + `pygments 2.21` (code → coloured text runs, **not** screenshots) | ✅ built a slide with 1 embedded picture, coloured code run and notes; re-read and confirmed |
| Diagrams / illustrations | hand-authored **SVG** → PNG via Playwright Chromium (`deviceScaleFactor: 2`) | ✅ rendered; Inter font available |
| PPTX → PDF | LibreOffice headless | ✅ converted; `pdftoppm` rasterises pages for visual QA |
| Handbooks → PDF | HTML/CSS → Chromium `page.pdf()` (rich layout, code blocks, diagrams) | ✅ text-extractable PDF produced |
| Code font | DejaVu Sans Mono (installed); Inter for text | ✅ must be named in PPTX; PDF/LibreOffice substitution to be checked per slide in QA |
| Python labs | venv + pinned `requirements.txt` per day | ✅ langgraph 1.2.25 stack installed |
| Not available | matplotlib, graphviz `dot`, mermaid-cli, `grandalf` | not needed (own SVG; `draw_mermaid()` returns text only) — the Mermaid *text* is shown in slides, the PNG is my SVG |

**Known limits to design around**
1. `python-pptx` cannot author timeline animations → progressive **build slides** + fade transition (see map §1). Stated openly in the deliverable.
2. LibreOffice render ≠ PowerPoint render; QA is on LibreOffice output, so keep layouts conservative (no autofit reliance, explicit font sizes, fixed boxes, ≥ 18 pt body, ≥ 14 pt code on 16:9).
3. No LLM or LangSmith credentials here → offline-first labs (see validation §5).

## 2. Repository layout

```
/ (repo root)
├─ README.md                        master guide (Phase 7)
├─ docs/phase1/                     this validation + plan
├─ tools/                           verify_api_*.py (kept as evidence), build scripts
├─ assets/{src,png}/                SVG sources, rendered PNGs, design tokens
├─ build/                           (gitignored) intermediates
├─ presentations/{pptx,pdf}/        Day_01…Day_07 (.pptx + .pdf)
├─ handbooks/                       instructor.pdf, student.pdf, course_overview.pdf (+ HTML sources)
├─ assessments/{student,instructor}/ quizzes, assignments, rubrics, answer keys
└─ langgraph_masterclass/
   ├─ common/                       model factory (offline fake | live), fixtures, helpers
   ├─ day_01 … day_06/              labs/, tests/, notebooks/, README.md, expected_output/,
   │                                requirements.txt, .env.example, exercises/, instructor/solutions/
   └─ day_07_capstone/              research_system/, api/, tests/, evals/, fixtures/, docs/
```

Rules: no secrets in code; `.env.example` only; `LLM_MODEL`/`LLM_PROVIDER` from env; notebooks mirror scripts and are executed with `nbclient` before commit (add `nbclient`, `ipykernel` to dev deps); solutions never under student folders.

## 3. Dependency matrix (per day)

| Day | Core | Extra |
|---|---|---|
| 1 | langgraph, langchain-core, pydantic | `langchain-anthropic` (optional live) |
| 2 | + | — |
| 3 | + `langgraph-checkpoint-sqlite` | — |
| 4 | + `langchain` (`create_agent`) | — |
| 5 | + `fastapi`, `uvicorn`, `httpx`, `pydantic-settings`*, `aiosqlite`* | *to verify install & use |
| 6 | + `pytest`, `pytest-asyncio`, `langsmith`, `openevals`* | *to verify |
| 7 | all of the above + `httpx` retrieval (Wikipedia REST, arXiv API, Crossref REST — all returned HTTP 200 from here) | recorded fixtures for tests |

Build-only (instructor machine, not student): `python-pptx`, `pygments`, `playwright` (Node), LibreOffice, `pdftoppm`.

## 4. Implementation requirements per deliverable

| Deliverable | Requirement |
|---|---|
| 7 PPTX | one generator script per day reading a YAML/Python slide spec; shared theme module (palette, fonts, layouts); code pulled from lab files by marker; speaker notes = teaching script excerpt; ≥ 1 embedded image on every non-code slide that the map assigns an asset |
| 7 PDFs | LibreOffice export of each PPTX, page count = slide count check |
| Instructor handbook | per day: objectives, prerequisites, 3-hour plan with minute marks, script, analogies, demos, walkthroughs, Q&A with expected answers, misconceptions, troubleshooting, lab + assignment instructions, recap — written from the slide spec so slides ≡ handbook |
| Student handbook | roadmap, ELI5 + technical definitions, diagrams, snippets, exercises, daily revision sheet, glossary, references |
| Labs | each script prints deterministic output in offline mode; `expected_output/*.txt` is **captured from a real run**, and a pytest test asserts it |
| Assessments | per day: 8 MCQ, 3 short-answer, 1 code-comprehension, 1 debugging challenge, 1 practical assignment; key with explanations; rubrics; weighting 20/30/50 |
| Capstone | see map Day 7; tests for each node, graph integration (scripted model + fixtures), HITL resume, persistence restart, API SSE, eval regression gate |
| References | one file listing every docs URL used, with fetch date; per-slide footnote where a technical claim is made |

## 5. Risks and mitigations

| Risk | Mitigation |
|---|---|
| API drift (langgraph 1.x moves fast; v2/v3 streaming, deprecations) | pin versions; probes in `tools/` re-run before freeze; each lab has a test |
| Live-LLM and LangSmith paths untestable here | offline-first; label live outputs "illustrative"; ask you to run the live smoke test with your keys (`make live-smoke`) |
| 207 slides quality | spec-driven generator + automated checks (overflow heuristics on char count/box size, image-embedded check, rasterise every page and review contact sheets) |
| Offline fake model feels unrealistic | scripted responses written to be realistic; same graph code for live |
| Capstone retrieval flakiness | fixtures for tests; live mode with timeouts, retries, per-source failure isolation |
| Scope (≈ 21 h of material) | phased; each phase committed so work is never lost |

## 6. Phase plan and continuation checklist

- [x] **Phase 1** — API validation, slide map, dependency plan (this folder)
- [x] **Phase 2** — design system and pilot (pilot deck since replaced by the full Day 1 deck)
- [x] **Phase 3** — Day 1 complete: labs, tests, notebook, 37-slide deck, handbook chapters, quiz
- [x] **Phase 4** — Days 2–6 complete (labs, tests, notebooks, decks, handbook chapters, quizzes)
- [x] **Phase 5** — student handbook, course overview, quizzes, rubrics, answer keys
- [x] **Phase 6** — capstone implementation, tests, eval, API, demo guide, Day 7 deck
- [x] **Phase 7** — QA from a clean venv (107 tests pass; 6 notebooks execute), deck audit, master README, setup guide, technical reference

Final deck sizes: 37 / 35 / 33 / 37 / 32 / 32 / 26 = 232 slides (the 207-slide map grew because walkthroughs are progressive build slides).

## 7. Decisions needed from you (defaults applied if you don't answer)

1. **Live LLM provider** for the optional live mode — default Anthropic (`langchain-anthropic`), model id supplied via `LLM_MODEL` env var by the student.
2. **Imagery** — default: original SVG illustrations/diagrams only. Alternative: also use an image-generation connector (Figma/Canva/ElevenLabs/vidIQ are connected) for hero art; this sends prompts to a third party and may spend credits, so I won't without your OK.
3. **Delivery of the Day-1 pilot** — default: after Phase 2 I show a 3-slide pilot for your sign-off before building all 7 decks.
4. **Course language/locale** — default English, US spelling.
