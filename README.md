# LangGraph Masterclass — Engineering Intelligent Agentic Systems

A complete 7-day (21-hour) course, plus a self-paced Day 0: slides, handbooks, tested labs, quizzes and a capstone. Python 3.11+, **LangGraph 1.2**. Everything runs **offline** — no API key needed.

The course is built for introductory to intermediate learners, including scientists who are new to programming agents. All week you build one **virtual lab assistant** for radioactive-decay data; each day adds one LangGraph idea to it. See [`docs/TEACHING_PLAN.md`](docs/TEACHING_PLAN.md).

## Quick start
```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cd langgraph_masterclass && pytest -q                  # 143 tests
python day_00_prework/labs/03_setup_check.py         # every line should say OK
python day_01/labs/05_decay_pipeline.py
```
Full instructions: [`docs/SETUP_GUIDE.md`](docs/SETUP_GUIDE.md) (PDF: `docs/Setup_Guide.pdf`).

## What is where
| Path | Contents |
|---|---|
| `presentations/pptx/` | 7 editable decks (Day_01 … Day_07), native text and colour-coded code, speaker notes, fade transitions |
| `presentations/pdf/` | the same decks as PDF |
| `handbooks/` | `Instructor_Handbook.pdf`, `Student_Handbook.pdf`, `Course_Overview.pdf` |
| `assessments/` | `Quizzes_Student.pdf`, `Quiz_Answer_Key.pdf` (answers + rubrics), `Final_Capstone_Assessment.pdf` |
| `langgraph_masterclass/day_00_prework` | self-paced setup, Python refresher and decay warm-up |
| `langgraph_masterclass/common/decay.py`, `common/data/` | the running science example: simulation, fits, reference half-lives, datasets |
| `langgraph_masterclass/day_01 … day_06` | `labs/`, `exercises/`, `instructor/solutions/`, `expected_output/`, `notebooks/`, `tests/`, README |
| `langgraph_masterclass/day_07_capstone/` | Autonomous AI Research & Intelligence System (+ ARCHITECTURE, DEMO_GUIDE, TESTING) |
| `docs/` | Setup guide, technical reference (md + PDF), planning documents (`docs/phase1/`) |
| `content/` | the single source of truth for slides, quizzes and handbooks (Python specs) |
| `tools/` | build scripts: diagrams, decks, PDFs, notebooks, API verification evidence |
| `assets/` | SVG sources and rendered PNG diagrams/illustrations |

## The seven days
| Day | Theme | Main lab: the decay lab assistant |
|---|---|---|
| 0 | Pre-work (self-paced) | Setup check, Python refresher, first half-life fit |
| 1 | Graphs, state and your first workflow | Load counts, subtract background, report a rate |
| 2 | Branching, parallel work and loops | Fit three models in parallel, measure until precise |
| 3 | Memory, reproducibility and human approval | Lab notebook per run, sign-off before publishing, replay |
| 4 | Tools and teams of agents | Analyst with tools, reviewer that hands work back |
| 5 | Long runs, progress and parallel experiments | Monte Carlo sweep with live progress |
| 6 | Testing and evaluating scientific agents | Known-answer evaluation and a regression gate |
| 7 | Capstone | Scientific question assistant (or extend the reference research system) |

Web API, deployment and security labs are kept as an optional track: [`docs/OPTIONAL_TRACK.md`](docs/OPTIONAL_TRACK.md). Defaults for open decisions (format, audience, grading): [`docs/COURSE_DECISIONS.md`](docs/COURSE_DECISIONS.md).

## Assessment
Default for a workshop: ungraded daily checks and a capstone demo. For a certificate course: daily quizzes **20 %** · practical assignments **30 %** · capstone **50 %**.

## Rebuilding the materials (maintainers)
```bash
pip install -r requirements-build.txt     # + LibreOffice, Poppler, Node + Playwright Chromium
python tools/course/gen_assets.py 1 2 3 4 5 6 7     # diagrams -> PNG
python tools/course/build_deck.py 1 2 3 4 5 6 7     # PPTX (prints layout warnings)
(cd presentations/pptx && soffice --headless --convert-to pdf --outdir ../pdf *.pptx)
python tools/course/build_repo_docs.py              # per-day READMEs + requirements
python tools/course/build_docs.py                   # handbooks, quizzes, guides
PDF_ENGINE=weasyprint python tools/course/build_docs.py   # same, without Playwright's Chromium (pip install weasyprint)
```
Slide code is extracted from the tested lab files via `# --8<-- [start:name]` markers, so slides cannot drift from tested code.

## Honest limits
- **Tested:** all labs, exercises' tests, the FastAPI apps and the capstone run offline (scripted model); notebooks execute.
- **Not tested here:** live-LLM mode, LangSmith cloud upload, and live Wikipedia/arXiv/Crossref retrieval at class time (the capstone replays *recorded real* responses; fixtures were recorded from the live APIs).
- Decks were checked in LibreOffice renders; a few code slides with long lines use 10–12 pt type. PowerPoint-native animations are not used (progressive build slides + fade transitions instead).
- The capstone verifier is a lexical-overlap heuristic, not proof of truth.

## Visual design and photo credits
The decks use a white slide background with dark code panels. Concept slides carry real photographs from Wikimedia Commons (public domain, CC0, CC BY or CC BY-SA) as analogies. They are not screenshots of the software. Every slide shows a credit line, the speaker notes carry the full source, and `assets/photos/CREDITS.md` lists every photo with author, licence and URL.
Rebuild: `python tools/course/fetch_photos.py` (throttled, resumable), `python tools/course/make_credits.py`, then `python tools/course/build_deck.py 1 2 3 4 5 6 7`.
