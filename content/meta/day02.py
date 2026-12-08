M = dict(
 title="Advanced Graph Construction & Control Flow", minutes=[("Recap quiz & warm-up", 10), ("Block 1: routing, reducers, Command", 45), ("Break", 10), ("Block 2: Send, loops, errors", 45), ("Lab", 55), ("Assignment, recap, preview", 10), ("Buffer", 5)],
 prereq="Day 1 completed: state, nodes, edges, compile.",
 objectives=["Route with conditional edges and a path map.", "Merge parallel writes with reducers and explain InvalidUpdateError.", "Use Command(update, goto) for combined update and routing.", "Fan out at run time with Send and combine with a reducer.", "Bound loops (recursion_limit) and handle failures with RetryPolicy and fallbacks."],
 misconceptions=[("Routers should do work.", "A router only decides; do work in nodes so it is testable and visible in the diagram."), ("Two parallel nodes writing one key just works.", "Without a reducer LangGraph raises InvalidUpdateError — by design."), ("Retry everything.", "Retry only transient errors (timeouts, 429s), never programmer errors.")],
 troubleshooting=[("Router returns a label not in the path map", "Add the label to the path map or return a node name directly."), ("GraphRecursionError", "The router never reaches END; fix the exit condition, set recursion_limit explicitly."), ("Parallel branch results missing", "Check the key has a reducer such as operator.add.")],
 glossary=[("Conditional edge", "An edge whose target is chosen by a router function."), ("Path map", "Dict mapping router labels to node names."), ("Command", "Return value carrying a state update and a goto."), ("Send", "Creates a run-time task for a node with its own input."), ("recursion_limit", "Maximum number of super-steps before GraphRecursionError."), ("RetryPolicy", "Config for retrying a node on selected exceptions.")],
 assignment="Add a 'no results' branch to the research workflow (exercise 1) and write two tests: one for the router, one for the fallback path. Submit code and test output.",
 labs=["01_conditional_routing.py", "02_reducers.py", "03_command_handoff.py", "04_send_parallel.py", "05_loops_termination.py", "06_error_handling.py", "07_research_workflow.py"])
Q = dict(
 mcq=[("What does a router function return?", ["State", "A label or node name", "A graph", "A reducer"], 1, "Routers return the next node's name (or a label in the path map)."),
  ("Two parallel nodes write the same plain key. Result?", ["Last wins", "InvalidUpdateError", "Merged", "Ignored"], 1, "No reducer → InvalidUpdateError."),
  ("Which reducer appends lists?", ["operator.sub", "operator.add", "max", "set"], 1, "operator.add concatenates lists."),
  ("Send is used for…", ["Retries", "Run-time fan-out", "Persistence", "Streaming"], 1, "One Send per item creates parallel tasks."),
  ("What stops a runaway loop?", ["Reducer", "recursion_limit", "Send", "Pydantic"], 1, "GraphRecursionError at the limit."),
  ("Command(update=..., goto=...) provides…", ["Update + routing", "Only routing", "Only update", "Retries"], 0, "It combines both."),
  ("RetryPolicy should retry…", ["All exceptions", "Transient errors you list", "Syntax errors", "Nothing"], 1, "Retry only transient failures."),
  ("A good fallback returns…", ["A stack trace", "An honest degraded answer", "Nothing", "A random value"], 1, "Degrade gracefully and flag it.")],
 short=[("Why is a reducer needed for parallel branches?", "Parallel nodes may write the same key in one step; the reducer defines how to combine updates deterministically.", ["parallel writes", "defines combine rule"]),
  ("Compare conditional edges with Command.", "Conditional edges route from state in the graph definition (visible in diagrams); Command lets a node update state and choose the next node dynamically.", ["static vs dynamic", "Command does both"]),
  ("How do you prevent infinite loops?", "Give the router a real exit condition, count rounds in state, and set recursion_limit; catch GraphRecursionError at the boundary.", ["exit condition", "recursion_limit"])],
 code=dict(code='def route(state):\n    return "run_command" if state["text"].startswith("/") else "small_talk"', q="What happens if the path map lacks 'small_talk'?", a="the run raises KeyError: 'small_talk' (verified in 1.2); every label the router can return must be in the path map."),
 debug=dict(code='class S(TypedDict):\n    items: list[str]\n# two parallel nodes each return {"items": ["x"]}', q="The run raises InvalidUpdateError. Fix it.", a="Declare a reducer: items: Annotated[list[str], operator.add]."),
 practical=dict(task="Build a graph that fans out one Send per URL-like string, 'fetches' each (simulated), isolates a failing item, and combines results with a reducer.", rubric=[("Send fan-out correct", 3), ("Reducer on results", 3), ("Failure isolated, run continues", 2), ("Tests", 2)]))
