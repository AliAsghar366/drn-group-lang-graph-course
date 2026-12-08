import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from pptx_theme import *
R = pathlib.Path(__file__).resolve().parents[2]
LAB = R / "langgraph_masterclass/day_01/labs/01_hello_graph.py"; PNG = R / "assets/png"
d = Deck("Day 1 · Architecture & Foundations")
d.title_slide(PNG/"D1-00_hero.png", "Langgraph Masterclass · Day 1", "Architecture &\nFoundations",
    "Engineering intelligent agentic systems — from first principles to production.", "3 hours  ·  Python  ·  LangGraph 1.2",
    notes="Welcome. Today: what a graph is, how state moves through it, and your first working graph. No API key needed.")
d.image_slide("The big idea", "Chains run in a line. Graphs make decisions.", PNG/"D1-02_chain_vs_graph.png", 1500, 720,
    caption="A chain only goes forward. A graph can branch, loop back and pause for a human, sharing one state.",
    notes="Ask: where have you seen a pipeline break because real work isn't a straight line? Pause on the red crosses, then show the graph side.")
d.image_slide("Explain it like I'm five", "Nodes are workers. Edges are conveyor belts.", PNG/"I1-03_workers_belts.png", 1400, 520,
    caption="Technically: a node is a Python function (state → partial update); an edge defines which node runs next.",
    notes="Walk left to right following the amber packet. The packet is the state. Each worker returns only what it changed.")
code = snippet(LAB, "build"); out = (R/"langgraph_masterclass/day_01/expected_output/01_hello_graph.txt").read_text()
src = "day_01/labs/01_hello_graph.py"
d.code_slide("Build it", "Your first graph in 7 lines", code, src, None,
    [("StateGraph(State) — the blueprint, typed by our State schema.", CYAN), ("Nodes are registered by name; edges wire the order.", BLUE),
     ("compile() validates the graph and returns a runnable.", GREEN)], notes="Read the code once end to end. Don't explain yet; the next two slides go line by line.")
d.code_slide("Walkthrough 1 of 2", "Register workers, then lay the belts", code, src, [1, 2, 3, 4, 5],
    [("add_node(name, fn): the name is how edges refer to the function.", CYAN), ("START and END are built-in markers, not nodes you write.", AMBER),
     ("Edges are fixed: clean → shout, always.", BLUE)], notes="Highlight lines 2-7. Common slip: typo in a node name in add_edge.")
d.code_slide("Walkthrough 2 of 2", "compile() seals the blueprint", code, src, [6],
    [("Checks the graph is well-formed before anything runs.", GREEN), ("Returns a runnable: invoke, stream, ainvoke, astream.", CYAN)], notes="Show that nothing executes until invoke.")
d.output_slide("Run it", "What the run prints", "python 01_hello_graph.py", out,
    [("invoke → the final state. text was overwritten; log was appended.", GREEN), ("stream(updates) shows each node's partial update, one per step.", CYAN),
     ("Graph nodes include the built-in __start__ and __end__.", AMBER)], src, notes="This output is verbatim from expected_output/01_hello_graph.txt.")
d.save(R / "presentations/pptx/Day_01_PILOT.pptx"); print("saved", len(d.slides), "slides")
