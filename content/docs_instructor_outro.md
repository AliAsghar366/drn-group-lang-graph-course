
# Assessment & Grading Guide

## Components
| Component | Weight | How to mark |
|---|---|---|
| Daily quizzes | 20 % | 35 points per day (see answer key); average of 7 days |
| Practical assignments | 30 % | Days 1–6 exercise/assignment, 10 points each using the day's rubric; average of 6 |
| Final capstone | 50 % | 100-point rubric in *Final_Capstone_Assessment.pdf* |

Suggested grade bands: ≥ 90 distinction · 75–89 pass with merit · 60–74 pass · < 60 not yet competent.

## Marking tips
- Mark reasoning, not wording. The model answers list key ideas; accept equivalent phrasing.
- For code answers, prefer learners who run their code. Ask for the test output.
- Capstone demos: allow 5 minutes plus 3 minutes of questions. Always ask "what is the weakest part of your system?".

## Honest testing statement (share with learners)
Everything runs and is tested **offline**. Live-LLM behaviour and LangSmith cloud tracing are optional and were not tested here; outputs from live models will differ from the captured outputs.

# Appendix — Quick reference of verified API facts
- `compile()` raises `ValueError` for an edge to an unknown node; unreachable nodes compile silently.
- Unmapped router label → `KeyError` at run time.
- Parallel writes to a key without a reducer → `InvalidUpdateError`.
- `interrupt()` re-runs the node from the top on resume.
- `ToolNode` needs a graph context; tool errors propagate unless `handle_tool_errors=True`.
- `create_react_agent` is deprecated; use `langchain.agents.create_agent`.
- `version="v2"` stream chunks are `{type, ns, data}`.
