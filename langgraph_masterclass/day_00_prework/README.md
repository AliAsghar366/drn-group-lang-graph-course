# Day 0 — Pre-work (about 3 hours, self-paced, one week before Day 1)

**Why:** Day 1 assumes you can run Python in a virtual environment and read functions that take and return dictionaries. This pre-work gets everyone there, so Day 1 is spent on LangGraph, not on installs.

## Learning goals
- Create a virtual environment, install the requirements and get a green setup check.
- Write small Python functions that take and return dictionaries, with type hints.
- Fit an exponential to decay data with numpy and compare it with the true half-life.
- Say in plain words what a language-model call returns and what a "tool call" is.

## Steps
1. **Setup (30 min).** Follow `docs/SETUP_GUIDE.md`, then:
   ```bash
   cd langgraph_masterclass/day_00_prework/labs
   python 03_setup_check.py        # every line must say OK
   ```
   Send a screenshot of the result to your instructor. If a line says MISSING, come to the help session before Day 1.
2. **Python refresher (60 min).** Read `labs/01_python_refresher.py` block by block, predict the output, run it, change one thing, run again.
3. **Science warm-up (45 min).** Run `labs/02_decay_warmup.py`. It simulates counts from a Ba-137m source and fits the half-life. Change the seed and the number of points: how does the uncertainty change?
4. **What an agent is (20 min).** Read this, then explain it to someone in your own words:
   - A **language model call** takes a list of messages and returns a message. That message is either text, or a request to call a **tool** (a function you wrote) with some arguments.
   - The model never runs the tool. **Your code** runs it and sends the result back as another message.
   - An **agent** is a loop: ask the model, run any tool it asked for, show it the result, ask again, until it answers in text.
   - **LangGraph** lets you draw that loop, and any other workflow, as a graph of Python functions that share a state, so you can add branches, retries, memory and human approval. In this course every lab runs with a scripted stand-in for the model, so results are reproducible and no API key is needed.

## Check for understanding
- Your setup check shows six OK lines.
- You can explain what `{**record, **update}` does in `01_python_refresher.py`.
- From the warm-up: with twice as many points, does the uncertainty roughly halve, or shrink by about 1.4? Why?

## Tests
```bash
cd langgraph_masterclass && pytest day_00_prework -q
```

## The running example
All week you build one "virtual lab assistant" for decay data. The shared code is in `common/decay.py` and the data in `common/data/` (simulated, deterministic; regenerate with `python common/data/make_data.py`).
