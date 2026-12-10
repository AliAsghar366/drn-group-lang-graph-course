"""Day 4 content spec — Tools, Agents & Multi-Agent Systems."""
import sys, pathlib
R = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(R / "tools/design"), str(R / "tools/course")]
from dsl import *

def ASSETS():
    import diagrams as D
    D.hero("D4-00_hero", "Day 4", seed=44)
    D.scene("I4-01_toolbox", "Tools are a toolbox with a label on every tool", [("gear", "Toolbox", "tools list", "what the agent may use"), ("book", "Label on each tool", "docstring + schema", "the model reads this"), ("person", "Worker picks one", "tool_calls", "model chooses"), ("report", "Result slip", "ToolMessage", "answer goes back")], "If the label is vague, the worker picks the wrong tool.")
    D.flow("D4-01_tool_schema", {"f": (16, 50, "@tool def add(a:int, b:int)", "cyan", "docstring + type hints", 300), "s": (58, 50, "JSON schema", "blue", "name · description · args", 240), "m": (90, 50, "model", "green", None, 110)},
        [("f", "s", "cyan", "auto"), ("s", "m", "cyan", "sees")], H=360, title="A @tool function becomes a schema the model can read")
    D.flow("D4-02_react", {"m": (22, 50, "model", "cyan", "decides", 150), "t": (58, 50, "ToolNode", "amber", "runs tool calls", 190), "e": (90, 50, "END", "pill", "green")},
        [("m", "t", "amber", "tool_calls?"), ("t", "m", "cyan", "ToolMessage", 90), ("m", "e", "cyan", "no tool calls", -70)], H=480, title="The ReAct loop: model ↔ tools until done")
    D.flow("D4-03_toolerr", {"m": (14, 50, "model", "cyan", None, 130), "t": (46, 50, "ToolNode", "amber", None, 160), "x": (80, 22, "crash", "red", "default: run dies", 170), "ok": (80, 78, "ToolMessage 'Error…'", "green", "handle_tool_errors=True", 280)},
        [("m", "t"), ("t", "x", "amber", "tool raises"), ("t", "ok", "cyan", "handled")], H=520, title="Tool errors: crash vs recover")
    D.flow("D4-04_create_agent", {"c": (22, 50, "create_agent(model, tools)", "cyan", "one call", 290), "g": (72, 50, "same graph as Lab 2", "green", "nodes: model, tools", 260)},
        [("c", "g", "cyan", "builds")], H=320, title="create_agent builds the loop you just wrote by hand")
    D.scene("I4-02_departments", "A subgraph is a department with its own whiteboard", [("folder", "Department", "Subgraph", "a graph inside a node"), ("whiteboard", "Own whiteboard", "Own state schema", "private details"), ("envelope", "Memo in / out", "shared keys or wrapper", "how it talks to parent"), ("person", "Company", "Parent graph", "sees only the memo")], "Subgraphs hide complexity and let teams own pieces independently.")
    D.flow("D4-05_subgraph", {"p": (14, 50, "parent", "cyan", "text", 140), "sg": (52, 50, "subgraph", "violet", "exclaim", 190), "o": (88, 50, "parent", "cyan", "text", 140)},
        [("p", "sg", "cyan", "shared key"), ("sg", "o")], H=360, groups=[(30, 12, 44, 76, "inside a node", "cyan")], title="Two ways to connect a subgraph")
    D.flow("D4-06_handoff", {"t": (14, 50, "triage", "cyan", None, 130), "b": (50, 24, "billing", "blue", "Command(goto)", 170), "k": (50, 76, "tech", "blue", "Command(goto)", 170), "h": (88, 50, "human", "red", "hop limit hit", 150)},
        [("t", "b", "amber"), ("t", "k", "amber"), ("b", "k", "muted", "", 40), ("k", "h", "amber", "too many hops")], H=540, title="Handoffs: agents pass control with Command")
    D.scene("I4-03_manager", "A supervisor is a manager who delegates and reads only summaries", [("manager", "Manager", "Supervisor", "plans and delegates"), ("person", "Specialists", "Sub-agents", "do focused work"), ("report", "Summary memo", "tool result", "not their whole chat"), ("shield", "Clean desk", "context isolation", "small prompts, fewer errors")], "The supervisor never reads the specialists' inner messages.")
    D.flow("D4-07_supervisor", {"u": (10, 50, "user", "pill", "green"), "s": (34, 50, "supervisor", "cyan", "tools = agents", 190), "a": (66, 24, "researcher", "violet", None, 160), "b": (66, 76, "analyst", "violet", None, 160), "e": (92, 50, "answer", "pill", "green")},
        [("u", "s"), ("s", "a", "amber", "ask"), ("s", "b", "amber", "ask"), ("a", "s", "muted", "summary", 40), ("s", "e")], H=560, title="Supervisor pattern: sub-agents wrapped as tools")
    D.flow("D4-08_team", {"r": (12, 50, "researcher", "violet", "finds notes", 170), "a": (38, 50, "analyst", "blue", "writes analysis", 180), "v": (66, 50, "reviewer", "amber", "APPROVE / REVISE", 190), "e": (92, 50, "done", "pill", "green")},
        [("r", "a"), ("a", "v"), ("v", "a", "muted", "REVISE", 90), ("v", "e", "cyan", "APPROVE")], H=460, title="Lab: research team with a review loop")

DAY = dict(n=4, dir="day_04", file="Tools_Agents_MultiAgent", label="Day 4 · Tools, Agents & Multi-Agent Systems", hero="D4-00_hero", slides=flat([
 title("LangGraph Masterclass · Day 4", "Tools, Agents &\nTeams", "From a graph that talks to a system that acts: tools, ReAct, subgraphs and supervisors.", "3 hours  ·  Python  ·  LangGraph 1.2", "Recap Day 3 briefly, then pivot: until now nodes were ours. Today the model chooses what to run."),
 quiz("Warm-up recap", "Day 3 in three questions", [("Side effects belong…", ["before interrupt", "after interrupt", "anywhere", "in edges"]), ("Cross-thread memory uses…", ["checkpointer", "Store", "reducer", "Send"]), ("invoke(None, config) means…", ["restart", "continue from checkpoint", "clear state", "fork"])], "Answers: B, B, B."),
 img("Explain it like I'm five", "Tools are a toolbox with a label on every tool", "I4-01_toolbox", "Technically: the model sees each tool's name, docstring and argument schema, and chooses by emitting a tool call.", "Stress: the docstring IS the prompt for that tool."),
 code("Code", "Define tools with @tool", "01_tools.py:tools", [("The docstring is what the model reads.", "c"), ("Type hints become the argument schema.", "b"), ("Plain Python functions — easy to unit test.", "g")], notes="Ask: if two tools have vague docstrings, what goes wrong? The model picks wrongly."),
 img("Concept", "From function to schema", "D4-01_tool_schema", "Good tools: one job, clear name, typed args, short docstring.", "Show the schema printed by the lab."),
 code("Code", "The schema the model sees", "01_tools.py:schema", [("Auto-generated from type hints.", "c")], notes="Compare to the output slide next."),
 out("Run it", "Name, description and schema", "python 01_tools.py", "01_tools.txt", [("The tool is a plain callable AND a schema.", "g"), ("tool: add -> 5 shows a ToolMessage answering call c1.", "c")], "The ToolMessage links back to the call id — the model can tell which answer belongs to which call."),
 code("Code", "ToolNode executes tool calls", "01_tools.py:toolnode", [("ToolNode runs whichever tools the last AI message requested.", "c"), ("It returns ToolMessages.", "g"), ("Standalone it needs a graph context, so we wrap it.", "a")], notes="Real gotcha we hit: ToolNode alone fails with 'Missing required config key'."),
 img("Concept", "The ReAct loop", "D4-02_react", "Reason + Act: loop until the model emits no tool calls.", "Link to Day 1's agent loop — now we implement it."),
 code("Code", "The loop by hand", "02_tool_loop_by_hand.py:graph", [("model node → conditional edge → tools node → back.", "c"), ("tools_condition routes: tools or END.", "b")], notes="Walk the five lines; this is the whole agent."),
 out("Run it", "Happy path, then a tool that raises", "python 02_tool_loop_by_hand.py", "02_tool_loop_by_hand.txt", [("Human → AI tool call → tool → AI answer.", "g"), ("A raising tool crashes the default ToolNode.", "r"), ("handle_tool_errors=True turns it into a message.", "a")], "Verbatim run: note the error text the model sees."),
 debug("Debug demo", "A tool raises and the whole run dies", "RuntimeError: boom: demo   (raised through ToolNode)", "By default ToolNode lets exceptions propagate. One bad tool call kills the entire graph run.", "ToolNode(tools, handle_tool_errors=True)\n# the error becomes a ToolMessage the model can react to",
   "Lab 2 shows both runs side by side."),
 img("Concept", "Crash vs recover", "D4-03_toolerr", "Production rule: tools fail; agents must survive.", "Pair with Day 2 retries: retry transient errors, report the rest to the model."),
 code("Code", "create_agent: the loop in one call", "03_create_agent.py:agent", [("langchain.agents.create_agent builds the graph for you.", "c"), ("create_react_agent is deprecated — don't use it.", "r")], notes="We verified in 1.x that create_react_agent warns; the lab asserts this."),
 out("Run it", "Same loop, one line", "python 03_create_agent.py", "03_create_agent.txt", [("Nodes: model, tools — identical to Lab 2.", "g"), ("Deprecation warning for create_react_agent: True.", "a")], "Moral: understand the loop before you use the helper."),
 img("Concept", "create_agent = the hand-built graph", "D4-04_create_agent", "Use the helper for speed; drop to StateGraph when you need custom control.", "Decision rule on the board."),
 img("Explain it like I'm five", "A subgraph is a department with its own whiteboard", "I4-02_departments", "Technically: a compiled graph used as a node of another graph.", "Why: modularity, team ownership, reuse."),
 code("Code", "Subgraph sharing state keys", "04_subgraph.py:shared", [("Easiest: add the compiled subgraph directly as a node.", "c"), ("Works when parent and child share state keys.", "g")], notes="Method A."),
 code("Code", "Subgraph with a wrapper node", "04_subgraph.py:wrapper", [("Wrapper maps parent state → child input → parent update.", "c"), ("Use when schemas differ.", "a")], notes="Method B."),
 out("Run it", "Both methods and namespaced streaming", "python 04_subgraph.py", "04_subgraph.txt", [("Method A and B both give the right result.", "g"), ("Stream shows ns depth: subgraph events carry a namespace.", "c")], "Streaming with subgraphs=True exposes inner steps."),
 img("Concept", "Two ways to connect a subgraph", "D4-05_subgraph", "Same idea, different schema contracts.", "Quick poll: which would you pick for a team that owns the child?"),
 code("Code", "Handoffs with Command", "05_handoffs_command.py:handoff", [("Agents route to each other with Command(goto=...).", "c"), ("Track hops to prevent ping-pong.", "r")], notes="Peer-to-peer collaboration without a central manager."),
 out("Run it", "A trail of handoffs, and a guard", "python 05_handoffs_command.py", "05_handoffs_command.txt", [("billing → tech: a clean trail.", "g"), ("Ping-pong guarded: too many hops → escalate to a human.", "a")], "Always bound agent-to-agent loops."),
 img("Concept", "Handoff topology", "D4-06_handoff", "Peer handoffs are flexible but need a hop limit and an escalation path.", "Compare with supervisor."),
 img("Explain it like I'm five", "A supervisor is a manager who reads only summaries", "I4-03_manager", "Technically: each sub-agent is wrapped as a tool the supervisor calls.", "Context isolation is the main win."),
 code("Code", "A sub-agent exposed as a tool", "06_supervisor_subagents.py:subagent", [("The sub-agent runs its own graph.", "c"), ("The tool returns only a short finding.", "g")], notes="The supervisor sees the return value, not the inner chat."),
 out("Run it", "Supervisor delegates and summarises", "python 06_supervisor_subagents.py", "06_supervisor_subagents.txt", [("ask_researcher is just a tool call to the supervisor.", "c"), ("It never saw the researcher's inner messages: True.", "g")], "Assertion in tests."),
 img("Concept", "Supervisor pattern", "D4-07_supervisor", "Central control, isolated contexts.", "Trade-off: extra hop of latency."),
 img("Lab", "Lab: research team with a review loop", "D4-08_team", "researcher → analyst → reviewer; REVISE loops back.", "Open 07_research_team.py."),
 code("Lab code", "Agent 1: the researcher", "07_research_team.py:agents[0:3]", [("A real create_agent with a search tool.", "c"), ("Its model is the offline scripted stand-in.", "a")], notes="Live LLMs swap in via common.get_chat_model."),
 code("Lab code", "Agent 2: the analyst (stand-in for an LLM)", "07_research_team.py:agents[4:11]", [("First draft cites one source; the revision cites all.", "c"), ("Deterministic, so tests can assert the loop.", "g")], notes="The policy reads the revision counter from the prompt."),
 code("Lab code", "Agent 3: the reviewer", "07_research_team.py:agents[12:15]", [("A rule here; an LLM-as-judge in production (Day 6).", "a"), ("APPROVE needs at least two cited sources.", "g")], notes="Routing in the supervisor reads this verdict."),
 out("Run it", "Revise once, then approve", "python 07_research_team.py", "07_research_team.txt", [("Reviewer asks for 2 sources; analyst revises; approved.", "g")], "The supervisor routes on the reviewer's verdict."),
 mistakes("Common mistakes", "Multi-agent mistakes", [("Every agent sees the full chat history", "Pass summaries; isolate context per agent"), ("Unbounded handoff loops", "Hop counter + escalate to a human"), ("Vague tool docstrings", "One job, clear name, typed args")], "Most multi-agent failures are context or loop failures, not model failures."),
 lab("Lab · 55 min", "Tools, agents and a team", ["Run all seven labs", "Break a tool and recover", "Add a fact-checker agent (exercise)", "Draw your team topology"], ["01_tools.py", "02_tool_loop_by_hand.py", "03_create_agent.py", "04_subgraph.py", "05_handoffs_command.py", "06_supervisor_subagents.py", "07_research_team.py"], ["pytest day_04 passes", "Fact-checker blocks unsupported claims", "You can explain supervisor vs handoff"], "Common blocker: ToolNode used outside a graph."),
 quiz("Knowledge check", "Four questions", [("What does the model read to choose a tool?", ["source code", "name + docstring + schema", "logs", "state"]), ("Tool raises with default ToolNode…", ["run crashes", "auto-retry", "ignored", "fallback"]), ("create_react_agent is…", ["recommended", "deprecated", "async only", "a node"]), ("Supervisor pattern's main win?", ["speed", "context isolation", "no LLM", "cheaper"])], "Answers: B, A, B, B."),
 recap("Recap", "What you can now do", ["Define tools the model can choose", "Build the ReAct loop and use create_agent", "Compose subgraphs", "Hand off and supervise agents safely"], "Day 5: streaming,\nasync and APIs", "Homework: exercise 1 and the quiz."),
]))


# --- Teaching plan v2 (docs/TEACHING_PLAN.md): 21 slides, one main lab; Command moved here from Day 2. Delete this block to restore the original deck. ---
_S = flat(DAY["slides"])
_K = lambda *ns: [_S[n - 1] for n in ns]
DAY["slides"] = [
 *_K(1, 2, 3, 4, 9, 10, 11, 14),
 code("Code", "Command: update state and choose the next node in one return", "04a_command_basics.py:node",
      [("Command(update=..., goto=...) does both jobs.", "c"), ("Annotate the return with Command[Literal[...]].", "b"), ("Don't also add a fixed edge from this node.", "r")],
      notes="Moved from Day 2: it makes more sense next to handoffs between agents."),
 out("Run it", "Command in action", "python 04a_command_basics.py", "04a_command_basics.txt", [("Small amounts route to auto-approval.", "g"), ("Large amounts route to a human.", "a")], "Ask: how would this look with a conditional edge instead?"),
 *_K(22, 25, 26, 34),
 code("Main lab", "Three tools from your own analysis code", "08_analyst_reviewer.py:tools[0:13]",
      [("The docstring is what the model reads.", "c"), ("Type hints become the argument schema.", "b"), ("Your code runs the tool, never the model.", "g")],
      notes="Ask: what goes wrong if the docstring says 'does stuff'?"),
 code("Main lab", "The reviewer hands work back with Command", "08_analyst_reviewer.py:handback",
      [("Rules a referee would apply: unit, uncertainty, agreement.", "c"), ("Command(goto='analyst') hands back with a note.", "a"), ("Three tries at most: every loop needs a stop rule.", "r")],
      notes="The reviewer is a rule here; on Day 6 we evaluate such checks properly."),
 out("Run it", "Revise once, then approve", "python 08_analyst_reviewer.py", "08_analyst_reviewer.txt",
     [("The first draft forgot the uncertainty.", "r"), ("The reviewer sent it back with a note.", "a"), ("The revision passes every rule.", "g")], "Point out the scripted policy stands in for an LLM: a real model would choose the tools itself."),
 lab("Main lab · 75 min", "An analyst with tools and a reviewer", ["Run 08_analyst_reviewer.py and read the trail", "Make the reviewer stricter: within 2 sigma", "Print the tool schemas the model sees", "Exercise 2: a particle-in-a-box tool"],
     ["labs/08_analyst_reviewer.py", "exercises/ex2_box_energy_tool.py"], ["pytest day_04 -q passes", "You can say who runs a tool", "Your tool's schema has n and width_nm"],
     "Subgraphs (lab 04) and the research team (lab 07) are optional practice."),
 quiz("Check for understanding", "Three questions", [("Who runs the tool?", ["the model", "your code", "the reviewer", "LangSmith"]), ("A vague docstring causes…", ["nothing", "wrong or missing tool choices", "a compile error", "faster runs"]),
      ("When does one agent beat a team?", ["never", "when the task is small and linear", "always", "with tools"])], "Answers: B, B, B."),
 challenge("Homework", "A quantum tool", "Write box_energy_ev(n, width_nm) with @tool and a clear docstring, and a reviewer rule: E2/E1 must equal 4.", "Use common.decay.particle_in_box_energy_ev; convert nm to m.", "day_04/exercises/ex2_box_energy_tool.py",
      "Solution: instructor/solutions/ex2_box_energy_tool.py."),
 recap("Recap", "What you can now do", ["Turn functions into tools", "Build the agent loop by hand and with create_agent", "Hand work over with Command", "Use a supervisor and subagents", "Give every loop a stop rule"],
       "Day 5: long runs,\nprogress and\nparallel sweeps", "Preview: tomorrow the assistant runs a 40-job Monte Carlo sweep with live progress."),
]
