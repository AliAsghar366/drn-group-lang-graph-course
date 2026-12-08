# Course Overview

## The promise
> **Explain it like the learner is five. Engineer it like the learner is a professional developer.**

In seven three-hour days (21 hours) you go from "what is a graph?" to a tested, evaluated, human-supervised research system built on **LangGraph 1.2** and Python.

## Who it is for
Intermediate to advanced Python developers. You should be comfortable with functions, dicts, type hints, `pip`/virtual environments and basic HTTP. No prior LLM or LangGraph experience is needed. **No API key is required** — every lab runs offline with a scripted model.

## What you will be able to do
- Design agent workflows as graphs: state, nodes, edges, routing, parallel work and loops.
- Persist and recover runs; keep short-term (thread) and long-term (Store) memory.
- Add human approval with `interrupt()` and resume safely.
- Build tool-using agents, subgraphs, handoffs and supervisor teams.
- Stream progress, run async, and serve a graph behind FastAPI with auth, validation and timeouts.
- Test, trace, evaluate and secure agents; gate changes with regression checks.
- Deliver a capstone: an **Autonomous AI Research and Intelligence System** whose report keeps retrieved evidence separate from model analysis.

## Schedule
| Day | Theme | Lab | Slides |
|---|---|---|---|
| 1 | Architecture & Foundations | Stateful conversational graph | 37 |
| 2 | Advanced Graph Construction & Control Flow | Multi-path research workflow | 35 |
| 3 | Persistence, Memory & Human-in-the-Loop | Approval assistant | 33 |
| 4 | Tools, Agents & Multi-Agent Systems | Research team with review loop | 37 |
| 5 | Streaming, Async & Production APIs | Streaming FastAPI service | 32 |
| 6 | Testing, Evaluation, Reliability & Security | Fix the unreliable agent | 32 |
| 7 | Capstone | Autonomous Research & Intelligence System | 26 |

Each day: 10 min recap · 45 min teaching · 10 min break · 45 min teaching · 55 min lab · 10 min assignment & preview · 5 min buffer (Day 7 is a build day).

## How each concept is taught (12 steps)
analogy → beginner explanation → visual → definition → architecture diagram → code → line-by-line walkthrough → expected output → real-world use → common mistakes → debugging demo → knowledge check.

## What is in the box
- 7 editable PowerPoint decks (+ PDFs) with diagrams, colour-coded code from the tested labs, real outputs, and speaker notes.
- Instructor Handbook (teaching scripts, timing, misconceptions, answers) and Student Handbook.
- Tested lab repository with exercises, instructor solutions and notebooks.
- Daily quizzes with answer keys and rubrics; final capstone assessment.
- Setup guide and technical reference.

## Assessment (100 %)
| Component | Weight |
|---|---|
| Daily quizzes (Days 1–7) | **20 %** |
| Practical assignments (Days 1–6 exercises) | **30 %** |
| Final capstone project | **50 %** |

## Honest scope statement
All labs and tests run offline and were executed in the build environment (107 automated tests in total, 19 of them for the capstone). **Live-LLM mode and LangSmith cloud upload were not exercised** (no credentials); they are documented as optional and illustrative. Capstone evidence comes from *recorded real responses* of Wikipedia, arXiv and Crossref; a live retrieval mode exists but is not part of the automated tests.
