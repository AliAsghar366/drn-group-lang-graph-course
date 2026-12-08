# Day 4 — Tools, Agents & Multi-Agent Systems

**Prerequisites:** Days 1–3.

## Objectives
- Define tools with @tool and explain how the model chooses them.
- Build the ReAct loop by hand with ToolNode and tools_condition.
- Handle tool errors with handle_tool_errors=True.
- Use langchain.agents.create_agent and know create_react_agent is deprecated.
- Compose subgraphs (shared keys vs wrapper).
- Implement handoffs with Command and a supervisor pattern with context isolation.

## Run it
```bash
cd langgraph_masterclass
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest day_04 -q                 # the tested labs
```

Run a lab: `python labs/<file>.py` (from inside the day folder). Expected output for every lab is in `expected_output/`.

## Labs
- `01_tools.py`
- `02_tool_loop_by_hand.py`
- `03_create_agent.py`
- `04_subgraph.py`
- `05_handoffs_command.py`
- `06_supervisor_subagents.py`
- `07_research_team.py`

## For students
- `exercises/` — starter files with `TODO`s (and tests that tell you when you're done).
- `notebooks/` — the same labs as runnable notebooks.

## For instructors
- `instructor/solutions/` — reference solutions. Don't hand out before the lab.

## Troubleshooting
- **Missing required config key from ToolNode** — Run ToolNode inside a graph rather than calling it standalone.
- **Deprecation warning for create_react_agent** — Use langchain.agents.create_agent.
- **Agents ping-pong forever** — Add a hop counter and an escalation path.

## Assignment
Add a fact-checker agent to the research team (exercise 1) that rejects analyses citing sources not present in the notes. Add a test proving an unsupported citation is rejected.
