# Course Overview

## The promise
> **Explain it like the learner is five. Engineer it like the learner is a professional developer.**

In seven three-hour days (21 hours), after a self-paced Day 0, you go from "what is a graph?" to a tested, evaluated, human-supervised scientific assistant built on **LangGraph 1.2** and Python. All week you build one **virtual lab assistant** for radioactive-decay data; each day adds one idea to it.

## Who it is for
Introductory to intermediate learners, including physics and other science students who are new to programming agents. Day 0 pre-work (about 3 hours) covers the Python, virtual environments and numpy you need. No prior LLM or LangGraph experience is needed. **No API key is required** — every lab runs offline with a scripted model.

## What you will be able to do
- Design agent workflows as graphs: state, nodes, edges, routing, parallel work and loops.
- Persist and recover runs; keep short-term (thread) and long-term (Store) memory.
- Add human approval with `interrupt()` and resume safely.
- Build tool-using agents, subgraphs, handoffs and supervisor teams.
- Stream progress from long runs and run many experiments at once with async (serving a graph behind FastAPI is an optional track).
- Test, trace, evaluate and secure agents; gate changes with regression checks.
- Deliver a capstone: a **scientific question assistant** (or an extension of the reference research system) whose report keeps computed results, retrieved evidence and model analysis apart.

## Schedule
| Day | Theme | Main lab (the decay lab assistant) | Slides |
|---|---|---|---|
| 0 | Pre-work, self-paced | Setup check, Python refresher, first half-life fit | — |
| 1 | Graphs, state and your first workflow | Decay pipeline | 20 |
| 2 | Branching, parallel work and loops | Fit three models in parallel, measure until precise | 20 |
| 3 | Memory, reproducibility and human approval | Lab notebook with sign-off and replay | 20 |
| 4 | Tools and teams of agents | Analyst with tools and a reviewer | 21 |
| 5 | Long runs, progress and parallel experiments | Monte Carlo sweep with live progress | 18 |
| 6 | Testing and evaluating scientific agents | Known-answer evaluation and a regression gate | 20 |
| 7 | Capstone | Scientific question assistant | 14 |

Each day: 10 min recap · 40 min teaching · 10 min break · 30 min teaching · 75 min main lab in pairs · 15 min check, homework and preview (Day 7 is a build and demo day). Web API, deployment and security labs are an optional track (`docs/OPTIONAL_TRACK.md`).

## How each concept is taught (12 steps)
analogy → beginner explanation → visual → definition → architecture diagram → code → line-by-line walkthrough → expected output → real-world use → common mistakes → debugging demo → knowledge check. The full arc is used for at most two headline ideas a day; other ideas get analogy → concept → code → output → check.

## What is in the box
- 7 editable PowerPoint decks (+ PDFs) with diagrams, colour-coded code from the tested labs, real outputs, and speaker notes.
- Instructor Handbook (teaching scripts, timing, misconceptions, answers) and Student Handbook.
- Tested lab repository with exercises, instructor solutions and notebooks.
- Daily quizzes with answer keys and rubrics; final capstone assessment.
- Setup guide and technical reference.

## Assessment (100 %)
Default for a workshop: ungraded daily checks plus the capstone demo. For a certificate course use the weights below.

| Component | Weight |
|---|---|
| Daily quizzes (Days 1–7) | **20 %** |
| Practical assignments (Days 1–6 exercises) | **30 %** |
| Final capstone project | **50 %** |

## Honest scope statement
All labs and tests run offline and were executed in the build environment (143 automated tests in total, 23 of them for the capstone). **Live-LLM mode and LangSmith cloud upload were not exercised** (no credentials); they are documented as optional and illustrative. Capstone evidence comes from *recorded real responses* of Wikipedia, arXiv and Crossref; a live retrieval mode exists but is not part of the automated tests.
