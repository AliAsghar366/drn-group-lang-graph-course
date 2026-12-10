# Day 4 — Tools, Agents & Multi-Agent Systems

**Prerequisites:** Day 3 main lab working; the Day 0 idea of a tool call.

## Objectives
- Turn a Python function into a tool with @tool, and explain why the docstring and type hints matter.
- Explain the protocol: the model asks for a tool, your code runs it.
- Build the model-and-tools loop by hand with ToolNode and tools_condition, then with create_agent.
- Hand work between agents with Command(goto=..., update=...) and with subagents called as tools.
- Decide what each agent sees, and give every loop a stop rule.

## Run it
```bash
cd langgraph_masterclass
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest day_04 -q                 # the tested labs
```

Run a lab: `python labs/<file>.py` (from inside the day folder). Expected output for every lab is in `expected_output/`.

## Main lab (75 minutes, in pairs)
- `08_analyst_reviewer.py` — the decay lab assistant, version 4

## Short labs the instructor demos in the teaching blocks
- `01_tools.py`
- `02_tool_loop_by_hand.py`
- `03_create_agent.py`
- `04a_command_basics.py`
- `05_handoffs_command.py`
- `06_supervisor_subagents.py`

## Optional (homework or the optional track, see docs/OPTIONAL_TRACK.md)
- `04_subgraph.py`
- `07_research_team.py`

## Exercises
- `exercises/ex2_box_energy_tool.py` (quantum stretch, recommended)
- `exercises/ex1_fact_checker.py` (research team, optional)

## Time plan (180 minutes)
- Recap question and yesterday's exercise: 10 min
- Teaching block 1: tools and the agent loop, by hand and with create_agent: 40 min
- Break: 10 min
- Teaching block 2: Command handoffs, supervisors, what each agent sees: 30 min
- Main lab in pairs: 75 min
- Check for understanding, homework, preview: 15 min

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
Write the particle-in-a-box tool (exercise 2), add it to the analyst's tools, and add the reviewer rule E2/E1 = 4. Submit the tool's JSON schema and one run's trail.
