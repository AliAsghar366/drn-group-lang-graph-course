# How to use this handbook

This handbook accompanies the slides. For each day you get: what you will learn, the key ideas in plain language, the code you will write, common mistakes, a debugging recipe, a glossary, and your assignment. Read the day's chapter **after** the session, then do the quiz.

## Three habits that make you fast
1. **Predict, then run.** Guess the output before you press Enter.
2. **Break it on purpose.** Change one thing and read the error.
3. **Draw the graph.** Many bugs are visible in a diagram (`get_graph().draw_mermaid()`).

## Setup in one minute
See *Setup_Guide.pdf*. Short version:
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cd langgraph_masterclass && pytest -q
```
No API key is needed.
