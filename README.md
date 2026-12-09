# LangGraph Masterclass — Engineering Intelligent Agentic Systems

A complete 7-day (21-hour) course: slides, handbooks, tested labs, quizzes and a capstone. Python 3.11+, **LangGraph 1.2**. Everything runs **offline** — no API key needed.

> *Explain it like the learner is five. Engineer it like the learner is a professional developer.*

## Quick start
```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cd langgraph_masterclass && pytest -q                  # 107 tests
python day_01/labs/01_hello_graph.py
```
Full instructions: [`docs/SETUP_GUIDE.md`](docs/SETUP_GUIDE.md) (PDF: `docs/Setup_Guide.pdf`).

## What is where
| Path | Contents |
|---|---|
| `presentations/pptx/` | 7 editable decks (Day_01 … Day_07), native text and colour-coded code, speaker notes, fade transitions |
| `presentations/pdf/` | the same decks as PDF |
| `handbooks/` | `Instructor_Handbook.pdf`, `Student_Handbook.pdf`, `Course_Overview.pdf` |
| `assessments/` | `Quizzes_Student.pdf`, `Quiz_Answer_Key.pdf` (answers + rubrics), `Final_Capstone_Assessment.pdf` |
| `langgraph_masterclass/day_01 … day_06` | `labs/`, `exercises/`, `instructor/solutions/`, `expected_output/`, `notebooks/`, `tests/`, README |
| `langgraph_masterclass/day_07_capstone/` | Autonomous AI Research & Intelligence System (+ ARCHITECTURE, DEMO_GUIDE, TESTING) |
| `docs/` | Setup guide, technical reference (md + PDF), planning documents (`docs/phase1/`) |
| `content/` | the single source of truth for slides, quizzes and handbooks (Python specs) |
| `tools/` | build scripts: diagrams, decks, PDFs, notebooks, API verification evidence |
| `assets/` | SVG sources and rendered PNG diagrams/illustrations |

## The seven days
| Day | Theme | Lab |
|---|---|---|
| 1 | Architecture & Foundations | Stateful conversational graph |
| 2 | Advanced Graph Construction & Control Flow | Multi-path research workflow |
| 3 | Persistence, Memory & Human-in-the-Loop | Approval assistant |
| 4 | Tools, Agents & Multi-Agent Systems | Research team with review loop |
| 5 | Streaming, Async & Production APIs | Streaming FastAPI service |
| 6 | Testing, Evaluation, Reliability & Security | Fix the unreliable agent |
| 7 | Capstone | Autonomous AI Research & Intelligence System |

## Assessment
Daily quizzes **20 %** · practical assignments **30 %** · capstone **50 %**.

## Rebuilding the materials (maintainers)
```bash
pip install -r requirements-build.txt     # + LibreOffice, Poppler, Node + Playwright Chromium
python tools/course/gen_assets.py 1 2 3 4 5 6 7     # diagrams -> PNG
python tools/course/build_deck.py 1 2 3 4 5 6 7     # PPTX (prints layout warnings)
(cd presentations/pptx && soffice --headless --convert-to pdf --outdir ../pdf *.pptx)
python tools/course/build_repo_docs.py              # per-day READMEs + requirements
python tools/course/build_docs.py                   # handbooks, quizzes, guides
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
