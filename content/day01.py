"""Day 1 content spec — Architecture & Foundations. Slides follow docs/phase1/02 map; code comes from labs via snippet markers."""
import sys, pathlib
R = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(R / "tools/design"), str(R / "tools/course")]
from dsl import *

def ASSETS():
    import make_assets_d1_pilot as P, diagrams as D
    for name, fn in (("D1-00_hero", P.hero), ("D1-02_chain_vs_graph", P.chain_vs_graph), ("I1-03_workers_belts", P.conveyor)):
        (D.OUT / f"{name}.svg").write_text(fn())
    D.flow("D1-roadmap", {"a": (10, 50, "Why graphs", "cyan", "chain vs graph"), "b": (30, 50, "State", "blue", "TypedDict · Pydantic"), "c": (50, 50, "Nodes & edges", "cyan", "build + run"),
        "d": (70, 50, "compile()", "blue", "validate · visualise"), "e": (90, 50, "Messages", "green", "conversation lab")},
        [("a", "b"), ("b", "c"), ("c", "d"), ("d", "e")], H=380, title="Today's map")
    D.scene("I1-01_cyoa", "A choose-your-own-adventure book vs a straight scroll", [("book", "Adventure book", "Graph", "pages that branch"), ("bookmark", "Your bookmark", "State", "where you are + what you carry"),
        ("switch", "'If X turn to p.12'", "Edge", "route on conditions"), ("notebook", "Notebook of choices", "Checkpoint", "resume any time")], "A scroll only goes down. A book lets you jump, loop back, and keep your place.")
    D.flow("D1-01_agent_loop", {"p": (15, 50, "Perceive", "cyan", "read the situation"), "d": (38, 25, "Decide", "blue", "LLM picks next step"), "a": (62, 50, "Act", "amber", "call a tool"), "o": (38, 78, "Observe", "green", "read the result"), "e": (88, 50, "Done?", "violet", "stop or loop")},
        [("p", "d"), ("d", "a"), ("a", "o"), ("o", "d", "muted", "loop"), ("a", "e")], H=620, title="An agent is a loop: perceive → decide → act → observe")
    D.flow("D1-03_usecases", {"r": (18, 30, "Retries", "amber", "flaky API? try again", 220), "b": (50, 30, "Branching", "cyan", "different path per input", 220), "h": (82, 30, "Human review", "green", "pause for approval", 230),
        "l": (18, 72, "Loops", "blue", "draft → critique → revise", 220), "p": (50, 72, "Parallel work", "violet", "search 3 sources at once", 240), "m": (82, 72, "Memory", "red", "resume tomorrow", 230)},
        [], H=520, title="Where graph workflows win")
    D.flow("D1-04_stack", {"lg": (50, 22, "LangGraph", "cyan", "orchestration: state · nodes · edges · persistence", 520), "lc": (50, 50, "LangChain", "blue", "building blocks: models · tools · messages · create_agent", 520),
        "ls": (50, 78, "LangSmith", "green", "observability: traces · evals · monitoring", 520)}, [("lg", "lc", "muted", "uses"), ("lc", "ls", "muted", "traced by")], H=560, title="LangGraph in the stack")
    D.scene("I1-02_whiteboard", "State is a whiteboard everyone in the kitchen writes on", [("whiteboard", "Kitchen whiteboard", "State", "the shared record"), ("person", "Cook", "Node", "reads, then writes"),
        ("pause", "Rule: write only YOUR line", "Partial update", "return what changed"), ("drops", "Order list grows", "Reducer", "append, don't overwrite")], "One board, many hands. Nobody copies the board — they add to it.")
    D.flow("D1-05_state_box", {"s": (50, 45, "State", "cyan", "text: str  ·  log: list[str]", 380), "n1": (14, 45, "node A", "blue"), "n2": (86, 45, "node B", "blue")},
        [("n1", "s", "cyan", "write"), ("s", "n2", "cyan", "read")], H=380, title="State is a typed dictionary all nodes share")
    D.flow("D1-06_anatomy", {"st": (10, 50, "START", "pill", "green"), "a": (35, 50, "clean", "cyan", "fn(state) → {text}"), "b": (62, 50, "shout", "cyan", "fn(state) → {text}"), "en": (88, 50, "END", "pill", "green")},
        [("st", "a", "cyan", "edge"), ("a", "b", "cyan", "edge"), ("b", "en", "cyan", "edge")], H=380, title="Anatomy: node = function · edge = ordering")
    D.flow("D1-07_transition", {"s0": (12, 25, "initial", "muted", "text='  Hello  '", 250), "s1": (50, 25, "after clean", "cyan", "text='hello'  log=[clean]", 280), "s2": (88, 25, "after shout", "green", "text='HELLO!'  log=[clean,shout]", 300),
        "c": (31, 72, "clean", "blue"), "h": (69, 72, "shout", "blue")}, [("s0", "s1", "cyan", "step 1"), ("s1", "s2", "cyan", "step 2")], H=480, title="State at each super-step")
    D.scene("I1-04_compile", "compile() seals the blueprint into a machine", [("report", "Blueprint", "StateGraph", "plans only; nothing runs"), ("magnifier", "Inspector", "compile()", "checks every wire"), ("gear", "Working machine", "Pregel runnable", "invoke · stream"), ("bolt", "Switch on", ".invoke()", "now it runs")],
        "Mistakes in the blueprint are cheaper to find before the machine starts.")
    D.flow("D1-08_compile", {"b": (14, 50, "StateGraph", "muted", "builder", 190), "c": (40, 50, "compile()", "cyan", "checks edges + names", 220), "r": (70, 50, "Compiled graph", "green", "invoke · stream · get_graph", 240), "x": (40, 85, "ValueError", "red", "unknown node in an edge", 230)},
        [("b", "c"), ("c", "r", "cyan", "ok"), ("c", "x", "amber", "bad edge")], H=520, title="What compile() checks (and what it does not)")
    D.flow("D1-09_mermaid", {"s": (10, 50, "__start__", "pill", "muted"), "a": (38, 50, "clean", "cyan"), "b": (64, 50, "shout", "cyan"), "e": (90, 50, "__end__", "pill", "muted")},
        [("s", "a"), ("a", "b"), ("b", "e")], H=300, title="draw_mermaid() of hello_graph")
    D.flow("D1-10_messages", {"m": (14, 50, "messages", "cyan", "[Human]", 200), "n": (50, 50, "chat node", "blue", "returns [AI reply]", 230), "r": (86, 50, "add_messages", "green", "appends → [Human, AI]", 260)},
        [("m", "n"), ("n", "r", "cyan", "reducer")], H=360, title="MessagesState: a list that appends instead of overwrites")

H1, H2 = "01_hello_graph.py", "04_conversation_agent.py"
DAY = dict(n=1, dir="day_01", file="Architecture_and_Foundations", label="Day 1 · Architecture & Foundations", hero="D1-00_hero", slides=flat([
 title("LangGraph Masterclass · Day 1", "Architecture &\nFoundations", "Engineering intelligent agentic systems — from first principles to production.", "3 hours  ·  Python  ·  LangGraph 1.2",
   "Welcome. Today we meet the three ideas everything else is built on: state, nodes and edges. No API key needed — every lab runs offline."),
 img("Today's map", "Five steps from 'what is a graph?' to a talking agent", "D1-roadmap", "Lab outcome: a stateful conversational graph you built, ran and visualised.",
   "Give the shape of the day: ~90 min teaching, 55 min lab. Promise: by the end everyone has a working conversation graph."),
 img("Explain it like I'm five", "A choose-your-own-adventure book vs a straight scroll", "I1-01_cyoa", "Technically: a graph is nodes (steps) and edges (which step next), plus state that travels with you.",
   "Ask who has read a choose-your-own-adventure. A scroll is a chain; the book is a graph. The bookmark and notebook are state and checkpoints — foreshadow Day 3."),
 img("Concept", "An agent is a loop: perceive → decide → act → observe", "D1-01_agent_loop", "The loop repeats until the model decides it is done — loops are exactly what chains cannot express.",
   "Define agentic AI plainly: software that decides its own next step. Trace one loop with a weather-lookup example."),
 img("★ Headline concept", "Chains run in a line. Graphs make decisions.", "D1-02_chain_vs_graph", "A chain only goes forward. A graph can branch, loop back and pause for a human, sharing one state.",
   "Ask: where has a pipeline of yours broken because real work isn't straight? Pause on the red crosses, then show the graph side."),
 img("Real-world use", "Where graph workflows win", "D1-03_usecases", "If you need any one of these six, a plain chain will fight you.", "Ask the room which of the six they hit most at work. Collect answers; we revisit them on Days 2–4."),
 img("Concept", "LangGraph in the stack: LangGraph, LangChain, LangSmith", "D1-04_stack", "LangGraph = control flow. LangChain = parts. LangSmith = visibility. You can use LangGraph alone.",
   "Common confusion: 'is LangGraph a LangChain replacement?' No — LangGraph orchestrates; LangChain supplies models/tools. Today we use only a few LangChain message classes."),
 img("★ Explain it like I'm five", "State is a whiteboard everyone in the kitchen writes on", "I1-02_whiteboard", "Technically: state is a typed schema; each node returns a partial update that is merged in.",
   "The kitchen metaphor carries the rest of the course. Key rule: each cook writes only their own line — nodes return what changed, not the whole board."),
 concept("State", "State = one typed dictionary the whole graph shares", [("You declare the shape once, as a schema.", "c"), ("Every node reads from it and returns a partial update.", "b"), ("LangGraph merges the update into state — overwrite by default.", "g"), ("Schema choices: TypedDict (light) or Pydantic (validated).", "a")], "D1-05_state_box",
   "Default merge is overwrite per key. Reducers (append instead) arrive in Day 2; messages are the first example today."),
 code("Code", "State as a TypedDict", "02_state_schemas.py:typed", [("TypedDict is only a hint for type checkers and LangGraph.", "c"), ("The node returns a partial update dict.", "b"), ("Nothing checks that age really is an int at runtime.", "r")], notes="Read aloud. Ask: what happens if age is the string 'banana'? Take guesses before the next slides."),
 code("Code", "The same state as a Pydantic model", "02_state_schemas.py:pydantic", [("Pydantic validates input: '42' becomes 42.", "g"), ("'banana' is rejected before any node runs.", "g"), ("Cost: a little validation overhead per step.", "a")], notes="Emphasise: with a Pydantic schema, nodes receive an object (state.age), not a dict (state['age'])."),
 out("Run it", "TypedDict accepts bad data silently; Pydantic refuses it", "python 02_state_schemas.py", "02_state_schemas.txt", [("TypedDict: the crash happens INSIDE the node, far from the cause.", "r"), ("Pydantic: rejected at the door with a clear error type.", "g"), ("Choose Pydantic at system boundaries.", "c")], "Verbatim output from the tested lab. The typed run failed inside the node because 'banana' + 1 is a TypeError."),
 mistakes("Common mistakes", "Two state mistakes everyone makes once", [("return state  — handing back the whole state from a node", "return {'text': new}  — return only what changed"), ("state['log'].append(x)  — mutating state in place", "return {'log': state['log'] + [x]}  — return a new value (Day 2 reducers make this automatic)")],
   "Mutation in place looks fine in tests but breaks checkpointing and parallel branches later. Plant the habit now."),
 img("★ Explain it like I'm five", "Nodes are workers. Edges are conveyor belts.", "I1-03_workers_belts", "Technically: a node is a Python function (state → partial update); an edge defines which node runs next.",
   "Walk left to right following the amber packet. The packet is the state. Each worker returns only what it changed."),
 img("Concept", "Anatomy of a graph: node, edge, START, END", "D1-06_anatomy", "START and END are built-in markers, not functions you write.", "Name each part with the room. Then flip to code on the next slide."),
 code("Build it", "Your first graph in 7 lines", "01_hello_graph.py:build", [("StateGraph(State): the blueprint, typed by our schema.", "c"), ("Nodes are registered by name; edges wire the order.", "b"), ("compile() validates and returns a runnable.", "g")], notes="Read once end to end. Don't explain yet; the next three slides go line by line."),
 walk("Walkthrough", "Register workers, lay the belts, seal the machine", "01_hello_graph.py:build", [
   ([1, 2], [("add_node(name, fn): the name is how edges refer to the function.", "c")]),
   ([3, 4, 5], [("START and END are markers. Edges here are fixed: clean → shout, always.", "a")]),
   ([6], [("compile() returns a runnable: invoke, stream, ainvoke, astream.", "g")])], "Highlight in turn. Common slip: a typo in a node name in add_edge — we break that on purpose in a few slides."),
 img("Trace", "State at each super-step", "D1-07_transition", "One step = one node runs, one update merges.", "Walk through 'initial → clean → shout'. Point out log grew: the node returned ['clean'] and it was appended."),
 out("Run it", "invoke returns the final state; stream shows each update", "python 01_hello_graph.py", "01_hello_graph.txt", [("invoke → the final state. text was overwritten; log was appended.", "g"), ("stream(updates) shows each node's partial update, one per step.", "c"), ("The graph also contains built-in __start__ and __end__ nodes.", "a")], "Verbatim from expected_output/01_hello_graph.txt."),
 img("Explain it like I'm five", "compile() seals the blueprint into a machine", "I1-04_compile", "Technically: compile() checks the graph and returns a runnable (Pregel) object.", "A blueprint can't run. compile() turns it into something you can invoke."),
 img("★ Concept", "What compile() checks — and what it doesn't", "D1-08_compile", "Verified in 1.2: unknown node names in edges raise ValueError. An unreachable node compiles silently.",
   "Honest teaching point: compile does not warn about unreachable nodes; we verified this. Use draw_mermaid() to see them."),
 debug("Debug demo", "A typo in an edge name", "ValueError: Found edge ending at unknown node `typo`", "add_edge('clean', 'typo') — the name does not match any add_node() name. Raised at compile(), not at run time.", ".add_edge('clean', 'shout')   # match the add_node name exactly\n# and: an orphan node with no edge compiles fine but never runs — check the diagram",
   "Break the lab live: change one edge name, run, read the message together. Then fix. Teach: read the last line of the error first."),
 code("Visualise", "See your graph with draw_mermaid()", "03_visualize.py:viz", [("get_graph() returns a drawable view of the compiled graph.", "c"), ("draw_mermaid() gives text any Mermaid renderer can draw.", "g")], notes="No network or extra install needed. Paste output into a Mermaid viewer or a README."),
 img("Result", "The rendered diagram of hello_graph", "D1-09_mermaid", "Same structure as the code — if the picture surprises you, the code has a bug.", "Always draw before you debug. Half of wiring bugs are visible at a glance."),
 img("Concept", "Messages as state: MessagesState and add_messages", "D1-10_messages", "A reducer says HOW to merge. For messages: append (and update by id).", "Preview of Day 2 reducers. MessagesState is a ready-made schema with one key, messages, using add_messages."),
 code("Lab code", "Conversation agent: the model factory", "04_conversation_agent.py:model", [("get_chat_model() returns an offline scripted model by default.", "c"), ("Set LLM_MODE=live to swap in a real model; graph code is unchanged.", "g")], notes="This is why every lab is deterministic and testable without keys."),
 code("Lab code", "Conversation agent: node and graph", "04_conversation_agent.py:graph", [("The node calls the model on the whole message list.", "c"), ("Returning {'messages': [reply]} appends via add_messages.", "g"), ("Same START → node → END shape as before.", "b")], notes="Compare to hello_graph: only the node body and the schema changed."),
 walk("Walkthrough", "Messages in, reply out", "04_conversation_agent.py:graph", [
   ([0, 1], [("The node: model.invoke on the history; MessagesState: one key, messages, with an append reducer.", "c")]),
   ([4, 5], [("StateGraph(MessagesState) + add_node: same builder pattern as hello_graph.", "b")]),
   ([6, 7, 8], [("One node, two fixed edges. This is the smallest chatbot graph.", "g")])], "Step through. Ask: what would we change to add a second node?"),
 out("Run it", "Two turns — and why a fresh invoke forgets", "python 04_conversation_agent.py", "04_conversation_agent.txt", [("Turn 2 answers correctly because WE passed the history back in.", "g"), ("A fresh invoke knows nothing — state is not stored between calls.", "r"), ("Day 3 fixes this with checkpointers.", "c")], "Set up the hook: who remembers the conversation between invokes? Nobody — yet."),
 lab("Lab · 55 min", "Build and extend your conversation graph", ["Run all four lab files", "Predict output before each run", "Break one edge on purpose and read the error", "Add your own node (exercise 1)"],
   ["01_hello_graph.py", "02_state_schemas.py", "03_visualize.py", "04_conversation_agent.py", "exercises/ex1_filter_node.py"], ["pytest day_01 passes", "Your diagram shows the new node", "You can explain overwrite vs append"],
   "Circulate. Common blockers: Python <3.11, forgetting to activate the venv, running from the wrong folder. Solutions are in instructor/solutions — don't show early."),
 quiz("Knowledge check", "Four quick questions", [("A node returns…", ["the whole state", "a partial update", "an edge", "a graph"]), ("compile() raises ValueError when…", ["edge names unknown node", "a node is unreachable", "state is empty", "never"]),
   ("TypedDict vs Pydantic: which validates input?", ["TypedDict", "Pydantic", "both", "neither"]), ("Why did the fresh invoke forget the name?", ["bug", "no memory between invokes", "model too small", "add_messages"])],
   "Answers: B, A, B, B. Have pairs vote, then reveal. Misconception to catch on Q2: unreachable nodes compile fine."),
 challenge("Challenge", "Add a profanity filter node", "Insert a node between START and chat that replaces banned words with '***' before the model sees them. Prove it works with a test input.", "Add node + rewire two edges. Return only {'messages': [...]} — remember add_messages appends by id.", "day_01/exercises/ex1_filter_node.py",
   "Expected: 10 min. Solution in instructor/solutions/ex1_filter_node.py. Stretch: make the word list configurable."),
 recap("Recap", "What you can now do", ["Explain chains vs graphs vs agent loops", "Define state with TypedDict or Pydantic", "Build, compile, run, stream and draw a graph", "Read a compile error and fix it", "Use MessagesState for conversations"],
   "Day 2: branching,\nreducers, parallel\nwork and loops", "Preview: tomorrow the graph learns to decide, split work in parallel, and stop itself. Homework: finish the exercise and quiz."),
]))


# --- Teaching plan v2 (docs/TEACHING_PLAN.md): 20 slides, one main lab. Delete this block to restore the original deck. ---
_S = flat(DAY["slides"])
_K = lambda *ns: [_S[n - 1] for n in ns]
DAY["slides"] = [
 dict(_S[0], subtitle="A lab assistant you build in seven days — today: state, nodes and edges.",
      notes="Welcome. All week we build one virtual lab assistant for radioactive-decay data; each day adds one LangGraph idea. Today: state, nodes and edges. No API key needed — every lab runs offline."),
 *_K(2, 4, 5, 8, 10, 12, 13, 14, 16, 21, 24, 27, 33),
 code("Main lab", "The lab assistant, version 1: two of its four nodes", "05_decay_pipeline.py:nodes[4:13]",
      [("Each node returns only the keys it owns.", "c"), ("Poisson counting: the uncertainty on N counts is sqrt(N).", "g"), ("The same pattern as hello_graph, with real science.", "b")],
      notes="Read the four nodes aloud. Ask: which keys does subtract_background change, and which does it leave alone?"),
 out("Run it", "Load, subtract, summarise, report", "python 05_decay_pipeline.py", "05_decay_pipeline.txt",
     [("stream(updates) shows the order the nodes ran.", "c"), ("The result has a value AND an uncertainty.", "g"), ("The full output also prints the Mermaid diagram.", "b")],
     "Predict-then-run: ask for a guess of the rate from the first bin (406 counts in 10 s) before running.", lines=(0, 5)),
 lab("Main lab · 75 min", "Build the decay pipeline", ["Run 05_decay_pipeline.py and read each node", "Draw the graph and match it to the code", "Break one edge on purpose and read the error", "Exercise 2: add an outlier_filter node"],
     ["labs/05_decay_pipeline.py", "exercises/ex2_outlier_filter.py", "common/data/ba137m_glitch.csv"], ["pytest day_01 -q passes", "Your diagram shows outlier_filter", "The glitch bin at t = 70 s is dropped"],
     "Pairs, rotate the driver every 15 minutes. Common blockers: venv not active, running from the wrong folder. The old chat lab and profanity filter are still in the repo as optional practice."),
 quiz("Check for understanding", "Three questions", [("subtract_background returns {'net': [...]}. What happens to 'counts'?", ["deleted", "kept unchanged", "overwritten", "None"]),
      ("An edge names a node you never added. When does it fail?", ["at invoke", "at compile()", "never", "at import"]), ("Why did the fresh conversation forget the name?", ["bug", "no memory between invokes", "model too small", "add_messages"])],
      "Answers: B, B, B. Then ask pairs to sketch on paper: what graph would run the outlier filter only when the data is noisy? (Answered tomorrow with a conditional edge.)"),
 challenge("Homework", "Add an outlier filter node", "Between load and subtract_background, drop any bin more than 5 sigma from the median of its neighbours. Run it on ba137m_glitch.csv.", "Return {'times', 'counts', 'dropped'}; rewire two edges; draw the graph.", "day_01/exercises/ex2_outlier_filter.py",
      "Solution: instructor/solutions/ex2_outlier_filter.py. Discussion point: why the median and not the mean?"),
 recap("Recap", "What you can now do", ["Explain script vs chain vs graph", "Define state with TypedDict or Pydantic", "Build, compile, run, stream and draw a graph", "Read a compile error and fix it", "Build the first version of the lab assistant"],
       "Day 2: decide,\nwork in parallel,\nloop until good", "Preview: tomorrow the assistant checks data quality, fits three models at once, and keeps measuring until the half-life is precise enough."),
]
