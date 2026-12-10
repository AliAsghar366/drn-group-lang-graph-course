# Teaching plan v2

The course keeps its LangGraph content but is reshaped for introductory to intermediate learners, especially physics students with little computational background. Three changes drive everything else:

1. **One running science example.** All week students build a "virtual lab assistant" for radioactive-decay data (`common/decay.py`, `common/data/`). Each day adds one LangGraph idea to it.
2. **One main lab a day (75 minutes).** The other labs become short instructor demos or optional homework.
3. **Less production plumbing.** FastAPI, deployment and prompt-injection material move to `docs/OPTIONAL_TRACK.md`.

Open questions and their defaults: `docs/COURSE_DECISIONS.md`.

## Daily template (180 minutes)
| Minutes | Block |
|---|---|
| 0–10 | Recap question and yesterday's exercise |
| 10–50 | Teaching block 1 (two ideas: analogy, code, predict the output, run) |
| 50–60 | Break |
| 60–90 | Teaching block 2 (one or two ideas plus a live debugging demo) |
| 90–165 | Main lab in pairs |
| 165–180 | Check for understanding, homework, preview |

## The week
| Day | LangGraph idea | Main lab | What the lab assistant can do |
|---|---|---|---|
| 0 | Setup, Python, numpy, what an agent is | `day_00_prework/` | Self-paced: green setup check, a first half-life fit |
| 1 | State, nodes, edges, compile | `05_decay_pipeline.py` | Load counts, subtract background, report a mean rate |
| 2 | Routing, Send, reducers, loops, retries | `08_decay_model_comparison.py` | Check data quality, fit three models in parallel, take more data until precise enough |
| 3 | Checkpoints, Store, interrupt, replay | `08_lab_notebook_signoff.py` | A lab notebook per run, calibration in long-term memory, human sign-off before publishing |
| 4 | Tools, agents, Command handoffs | `08_analyst_reviewer.py` | An analyst agent with fit, lookup and unit tools; a reviewer that hands back work |
| 5 | Streaming, async | `07_monte_carlo_sweep.py` | A 40-run Monte Carlo sweep with live progress, runs overlapping |
| 6 | Tests, evaluation, regression gate | `09_evaluate_decay_assistant.py` | Known-answer evaluation and a gate that catches a background bug |
| 7 | Capstone | `day_07_capstone/science_option/` | Literature or reference evidence plus own calculation, approved by a human |

Concept moves: `Command` is taught on Day 4 with handoffs (lab `day_04/labs/04a_command_basics.py`, moved from Day 2).

## Slides
Each deck now has 14 to 21 slides (133 in total, down from 232). The full 12-step arc is kept for at most two headline ideas a day; other ideas use analogy, concept, code, output, check. Specs: `content/day01.py` … `content/day07.py`; rebuild with `python tools/course/build_deck.py 1 2 3 4 5 6 7`.

## Checks for understanding
Each deck ends with a knowledge check, and each day's quiz (`content/meta/dayNN.py`, `Q`) has two new questions on the decay lab.

## Still to rebuild
The handbook, quiz and capstone PDFs (`handbooks/`, `assessments/`) still show the original course. Their sources are updated (`content/meta/`, `content/docs_*.md`); rebuild them on a machine with Playwright's Chromium:
```bash
pip install -r requirements-build.txt
python tools/course/build_docs.py
```
