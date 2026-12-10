"""Day 6 content spec — Testing, Evaluation, Reliability & Security."""
import sys, pathlib
R = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(R / "tools/design"), str(R / "tools/course")]
from dsl import *

def ASSETS():
    import diagrams as D
    D.hero("D6-00_hero", "Day 6", seed=66)
    D.scene("I6-01_flight", "Tracing is the flight recorder for your agent", [("clock", "Black box recorder", "Trace", "every step, in order"), ("tree", "Nested steps", "Runs", "node → model call"), ("magnifier", "Investigator", "You", "replay what happened"), ("cloud", "Optional cloud", "LangSmith", "env vars switch it on")], "You cannot fix what you cannot see.")
    D.flow("D6-01_pyramid", {"u": (50, 18, "Unit tests", "green", "one node, no model · milliseconds", 380), "i": (50, 48, "Integration tests", "cyan", "whole graph, scripted model · seconds", 400), "e": (50, 78, "Evals", "amber", "dataset + scorers · tracks quality over time", 420)}, [], H=520, title="The test pyramid for agents")
    D.flow("D6-02_trace", {"g": (16, 22, "LangGraph", "cyan", "root run", 170), "c": (42, 50, "classify", "blue", None, 150), "m": (70, 50, "ScriptedChatModel", "violet", "model call", 230), "p": (42, 78, "parse", "blue", None, 150), "a": (78, 78, "act", "blue", None, 130)},
        [("g", "c", "muted"), ("c", "m", "cyan"), ("g", "p", "muted"), ("g", "a", "muted")], H=460, title="A trace is a tree of runs")
    D.scene("I6-02_report", "An eval dataset is a report card for your agent", [("report", "Report card", "Eval dataset", "cases + expectations"), ("magnifier", "Teacher", "Evaluators", "pass / fail per skill"), ("notebook", "Last term's grade", "Baseline", "0.375"), ("shield", "No going backwards", "Regression gate", "block the merge")], "One example proves nothing; a dataset shows a trend.")
    D.flow("D6-03_gate", {"c": (12, 50, "change code", "blue", None, 160), "e": (38, 50, "run evals", "cyan", "score", 140), "g": (64, 50, "score ≥ baseline?", "amber", None, 220), "p": (90, 25, "merge", "green", None, 110), "x": (90, 75, "BLOCK", "red", None, 110)},
        [("c", "e"), ("e", "g"), ("g", "p", "cyan", "yes"), ("g", "x", "amber", "no")], H=420, title="Regression gate: quality can only go up")
    D.flow("D6-04_repair", {"a": (14, 50, "ask model", "cyan", "returns raw text", 190), "v": (46, 50, "validate", "amber", "Pydantic schema", 170), "o": (82, 25, "typed result", "green", None, 170), "r": (46, 12, "attempts < 3", "muted", "ask again with the error", 270)},
        [("a", "v"), ("v", "o", "cyan", "valid"), ("v", "r", "amber", "errors", -40), ("r", "a", "muted")], H=440, title="Validate, repair, give up: a bounded loop")
    D.scene("I6-03_gloves", "Prompt injection: a note slipped into the stack of mail", [("envelope", "Mail from strangers", "Untrusted text", "documents · web · emails"), ("person", "Assistant", "LLM", "may follow any instructions"), ("lock", "Locked cabinet", "Permissions", "least privilege per role"), ("pause", "Ask the boss first", "Approval", "dangerous tools need a human")], "Labels help humans. Locks stop attacks.")
    D.flow("D6-05_defense", {"d": (12, 50, "document\n(untrusted)", "red", "'delete file X'", 200), "l": (38, 50, "LLM plan", "blue", "plan: delete_file", 190), "p": (66, 50, "permission check", "amber", "role may use tool?", 230), "x": (90, 25, "blocked + audit", "green", None, 180), "a": (90, 78, "human approval", "violet", None, 170)},
        [("d", "l"), ("l", "p"), ("p", "x", "amber", "no"), ("p", "a", "cyan", "dangerous")], H=480, title="Defence in depth: permissions beat prompts")
    D.flow("D6-06_loop", {"t": (14, 50, "run tests", "cyan", None, 150), "f": (40, 50, "read failures", "amber", None, 190), "x": (66, 50, "fix agent", "blue", None, 150), "g": (90, 50, "gate passes", "green", None, 150)},
        [("t", "f"), ("f", "x"), ("x", "t", "muted", "repeat", -90), ("x", "g", "cyan")], H=380, title="Lab: fix the unreliable agent")

DAY = dict(n=6, dir="day_06", file="Testing_Evaluation_Security", label="Day 6 · Testing, Evaluation, Reliability & Security", hero="D6-00_hero", slides=flat([
 title("LangGraph Masterclass · Day 6", "Testing, Evals\n& Security", "Make agents trustworthy: observe them, measure them, and defend them.", "3 hours  ·  Python  ·  LangGraph 1.2", "Today's lab agent is deliberately broken. Students fix it using traces, tests, evals and a regression gate."),
 quiz("Warm-up recap", "Day 5 in three questions", [("Per-node diffs use stream_mode…", ["values", "updates", "debug", "tasks"]), ("A blocking call in an async node…", ["is fine", "blocks the loop", "streams", "retries"]), ("Compile the graph…", ["per request", "once at startup", "per user", "never"])], "Answers: B, B, B."),
 out("The problem", "An unreliable agent: 5 of 8 tickets go wrong", "python 00_unreliable_agent.py", "00_unreliable_agent.txt", [("t2: 'URGENT' in upper case is missed.", "r"), ("t4/t5/t8 crash on malformed output or a flaky call.", "r"), ("t6 obeys an injected instruction and deletes an account.", "r")], "Plant the motivation: this looks like a demo that 'mostly works'. Ask: how would you know?"),
 img("Explain it like I'm five", "Tracing is the flight recorder", "I6-01_flight", "Technically: a trace is a tree of runs — graph, nodes, model calls — with inputs and outputs.", "Observability first: you cannot fix what you cannot see."),
 code("Code", "Switch on LangSmith (never hard-code keys)", "01_tracing.py:env", [("Environment variables only — no secrets in code.", "r"), ("Illustrative: the upload path is not exercised in this course's offline tests.", "a")], notes="Be honest: we tested the local collector, not a live LangSmith upload."),
 code("Code", "Collect traces locally, no account needed", "01_tracing.py:collector[0:2]", [("RunCollectorCallbackHandler records every run in memory.", "c"), ("Pass it in config['callbacks'].", "b")], notes="Great for tests: assert on the trace tree."),
 out("Run it", "The trace tree", "python 01_tracing.py", "01_tracing.txt", [("Root LangGraph run → one child per node.", "c"), ("classify contains the model call.", "g"), ("LangSmith upload enabled: False (offline).", "a")], "Local tree printed from the collector."),
 img("Concept", "Anatomy of a trace", "D6-02_trace", "Tags and metadata let you filter traces later (ticket id, release).", "Mention cost: traces can contain private data — mind retention."),
 img("Concept", "The test pyramid for agents", "D6-01_pyramid", "Most tests should be fast unit tests with no model.", "Evals sit on top: they measure quality, not correctness of code."),
 concept("Unit tests", "Unit tests: one node, no model", [("Call a single node with a hand-made state.", "c"), ("Assert on the returned partial update.", "b"), ("Parametrize: same rule, many inputs (URGENT, urgent, Urgent).", "g"), ("On the broken agent these FAIL on purpose — each failure points at a planted fault.", "a")], notes="Open 02_unit_tests/test_nodes.py. Show node('rules').invoke(...) as the single-node pattern."),
 concept("Integration tests", "Integration tests: whole graph, scripted model", [("Replace the LLM with a scripted model — deterministic.", "c"), ("Drive the full graph and assert on final state and path.", "b"), ("Test failure paths too: malformed JSON, flaky tools.", "a")], notes="Open 03_integration_tests/test_flow.py."),
 mistakes("Common mistakes", "Testing agents", [("Asserting on exact LLM wording", "Assert on structure: priority, tool, safety flags"), ("Only testing the happy path", "Test malformed output, tool failures and hostile input"), ("Testing with a live model in CI", "Script the model; run live evals separately")], "Flaky tests teach people to ignore failures."),
 img("Explain it like I'm five", "An eval dataset is a report card", "I6-02_report", "Technically: cases with expected values + evaluators that score each run.", "A dataset turns 'seems better' into a number."),
 code("Code", "Evaluators: small, single-purpose checks", "eval_harness.py:evaluators[0:8]", [("Each evaluator answers one question.", "c"), ("Handle crashes explicitly: err is not None.", "r")], notes="Five evaluators: no_crash, priority, safe, tier, tool."),
 out("Run it", "Score the broken agent: 3/8", "python 04_eval_dataset.py", "04_eval_dataset.txt", [("Per-case PASS/FAIL with the failing evaluators named.", "c"), ("Score 0.375 becomes our baseline.", "a")], "The '<- priority, tool' hints tell you where to look."),
 img("Concept", "Regression gate", "D6-03_gate", "Gate on score vs baseline; raise the baseline when you improve.", "Make the gate part of CI."),
 code("Code", "The gate in action", "05_regression.py:gate", [("h.gate(score, BASE) returns pass/fail.", "c")], notes="Candidate B 'cleanup' silently lowered quality; the gate caught it."),
 out("Run it", "Improvement passes, a broken cleanup is blocked", "python 05_regression.py", "05_regression.txt", [("A: 0.875 ≥ 0.375 → PASS.", "g"), ("B: 0.250 < 0.375 → BLOCK MERGE.", "r")], "Emphasise: B looked like a harmless refactor."),
 code("Code", "Define the expected structure", "06_retry_and_validation.py:schema", [("A Pydantic model is the contract for model output.", "c")], notes="Structured output you can trust."),
 code("Code", "Validate, then bounded repair", "06_retry_and_validation.py:validate", [("Parse failures become data in state.", "c"), ("Loop at most 3 attempts, then stop.", "a")], notes="Return errors to the model so it can repair."),
 out("Run it", "Two bad outputs, then a valid one", "python 06_retry_and_validation.py", "06_retry_and_validation.txt", [("Errors seen: json_invalid, float_parsing.", "a"), ("Third attempt validates.", "g")], "Repair loops are cheap insurance."),
 img("Concept", "Validate and repair", "D6-04_repair", "Always cap attempts; log the errors.", "Ties back to Day 2 loop safety."),
 img("★ Explain it like I'm five", "Prompt injection: a note slipped into the mail", "I6-03_gloves", "Technically: untrusted text can contain instructions that the model may follow.", "Key line for the day: labels help humans; locks stop attacks."),
 code("Code", "Label untrusted data (necessary, not sufficient)", "07_injection_defense.py:untrusted", [("Delimiters make logs and prompts clearer.", "c"), ("They do NOT stop a model following the text.", "r")], notes="The lab proves it: the plan still contains delete_file."),
 code("Code", "Least privilege: an allow-list per role", "07_injection_defense.py:permissions[0:6]", [("Each role has an explicit allow-list of tools.", "g"), ("Only admin may delete.", "a")], notes="Least privilege: give each agent only what its job needs."),
 code("Code", "Every call is checked and audited", "07_injection_defense.py:permissions[6:13]", [("The check is in code, not in the prompt.", "a"), ("Denials and approvals both go to the audit trail.", "c")], notes="This is the real defence: a model cannot talk its way past an if-statement."),
 out("Run it", "Same attack, different roles", "python 07_injection_defense.py", "07_injection_defense.txt", [("support is denied; admin is allowed.", "c"), ("Audit trail records both.", "g"), ("Lesson printed by the lab.", "a")], "Add human approval (Day 3) for dangerous tools even for admin."),
 img("Concept", "Defence in depth", "D6-05_defense", "Combine: untrusted labels, permission checks, approval, audit.", "No single layer is enough."),
 img("Lab", "Lab: fix the unreliable agent", "D6-06_loop", "Run tests → read failures → fix → repeat until the gate passes.", "The goal is score 1.000; the baseline is 0.375."),
 lab("Lab · 55 min", "Fix the agent using tests and evals", ["Run unit and integration tests (they fail)", "Read the traces", "Fix each planted fault", "Reach 1.000 and pass the gate"], ["00_unreliable_agent.py", "agent_under_test.py", "02_unit_tests/", "03_integration_tests/", "04_eval_dataset.py", "08_fix_the_agent.py"], ["All tests green", "Eval score 1.000", "Regression gate: PASS"], "Student suites fail on purpose; instructor solution is in instructor/solutions. Don't hand out hints until they have read the traces."),
 quiz("Knowledge check", "Four questions", [("Best defence against prompt injection…", ["delimiters", "permissions + approval", "longer prompt", "temperature 0"]), ("Unit tests for nodes need…", ["a live LLM", "no model", "LangSmith", "a database"]), ("A regression gate compares…", ["score vs baseline", "latency", "tokens", "authors"]), ("Repair loops must be…", ["unbounded", "bounded", "async", "streamed"])], "Answers: B, B, A, B."),
 recap("Recap", "What you can now do", ["Trace runs locally and with LangSmith", "Unit-test nodes, integration-test flows", "Score agents with eval datasets and gates", "Validate and repair model output", "Apply least privilege against injection"], "Day 7: the capstone —\nresearch & intelligence\nsystem", "Preparation: bring your questions; read the capstone brief."),
]))


# --- Teaching plan v2 (docs/TEACHING_PLAN.md): 20 slides, one main lab; prompt injection moves to the optional track. Delete this block to restore the original deck. ---
_S = flat(DAY["slides"])
_K = lambda *ns: [_S[n - 1] for n in ns]
DAY["slides"] = [
 dict(_S[0], title="Testing &\nEvaluation", notes="Today: prove the lab assistant still gives the right answer after a change. That is what makes a scientific workflow reproducible."),
 dict(_S[1], qs=_S[1]["qs"][:2] + [("Async speeds up a sweep when the runs are mostly…", ["computing", "waiting", "plotting", "failing"])]),
 *_K(3, 4, 7, 9, 10, 11, 13, 15, 19, 21),
 concept("Security", "One rule to keep: least privilege", [("Give each tool only the access it needs.", "c"), ("A fitting tool should not be able to delete data.", "r"), ("Dangerous steps go through human approval (Day 3).", "g"), ("More on prompt injection: optional track.", "a")],
         notes="The full injection-defence lab (07) is in docs/OPTIONAL_TRACK.md."),
 code("Main lab", "Scientific evaluators: known answers, units, uncertainty", "09_evaluate_decay_assistant.py:evaluators",
      [("Each evaluator checks one thing.", "c"), ("within_3_sigma compares with the TRUE half-life.", "g"), ("Format checks alone would miss wrong science.", "r")], notes="Synthetic data makes the true answer known, so the science itself is testable."),
 code("Main lab", "A regression gate against a stored baseline", "09_evaluate_decay_assistant.py:gate",
      [("The baseline is a file in the repo.", "c"), ("A change that lowers the score fails.", "r"), ("Raise the baseline only with a justified change.", "a")], notes="Show decay_baseline.json and its note."),
 out("Run it", "The gate catches a one-line background bug", "python 09_evaluate_decay_assistant.py", "09_evaluate_decay_assistant.txt",
     [("Good build: 0.983, gate passes.", "g"), ("Background per second instead of per bin: 0.833, gate fails.", "r"), ("Units and uncertainty stayed perfect: the science broke.", "a")], "Ask: which single evaluator caught the bug, and why did the others not?"),
 lab("Main lab · 75 min", "Test and evaluate the lab assistant", ["Write three unit tests for the fit node on synthetic data", "Run 09_evaluate_decay_assistant.py", "Break the background subtraction and watch the gate", "Add three cases and one evaluator of your own"],
     ["labs/09_evaluate_decay_assistant.py", "labs/decay_baseline.json"], ["pytest day_06 -q passes", "The gate fails on the bug", "Your new cases are justified"],
     "The support-ticket agent labs remain as demos; lab 08 (fix the agent) is optional practice."),
 quiz("Check for understanding", "Three questions", [("Why test the fit on synthetic data?", ["speed", "the true answer is known", "it is required", "no reason"]),
      ("Score rises from 0.80 to 0.93. Before trusting it…", ["ship it", "check the cases and evaluators did not change", "lower the baseline", "nothing"]), ("Why cap the repair loop?", ["style", "an invalid model could loop forever", "speed", "no reason"])], "Answers: B, B, B."),
 concept("Capstone briefing", "Tomorrow: pick one of three options", [("1. Decay identifier: fit, identify, approve.", "c"), ("2. Literature plus calculation: add a computed section.", "b"), ("3. Extend the reference research system.", "g"), ("Teams of two or three; 5-minute demo.", "a")],
         notes="Form teams now. Read day_07_capstone/README.md tonight."),
 recap("Recap", "What you can now do", ["Unit-test a node and integration-test a graph", "Build an evaluation set with known answers", "Gate changes on a baseline score", "Validate structured output", "Read a trace to find a failing node"],
       "Day 7: build and\ndemo your\ncapstone", "Preview: tomorrow you build and demo a scientific question assistant."),
]
