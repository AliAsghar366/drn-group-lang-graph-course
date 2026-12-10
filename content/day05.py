"""Day 5 content spec — Streaming, Async & Production APIs."""
import sys, pathlib
R = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(R / "tools/design"), str(R / "tools/course")]
from dsl import *

def ASSETS():
    import diagrams as D
    D.hero("D5-00_hero", "Day 5", seed=55)
    D.scene("I5-01_tap", "Streaming is a tap; invoke() waits for the whole bucket", [("drops", "Water drops", "Stream chunks", "see progress early"), ("clock", "Waiting for a full bucket", "invoke()", "nothing until done"), ("person", "Thirsty user", "UI", "wants feedback now"), ("gear", "Choose a mode", "stream_mode", "what each drop contains")], "Users forgive slow answers they can watch arrive.")
    D.flow("D5-01_modes", {"v": (18, 20, "values", "cyan", "full state each step", 230), "u": (50, 20, "updates", "blue", "what each node changed", 250), "m": (82, 20, "messages", "green", "LLM tokens", 200),
        "c": (18, 62, "custom", "amber", "get_stream_writer()", 230), "k": (50, 62, "checkpoints / tasks", "violet", "persistence events", 250), "d": (82, 62, "debug", "muted", "everything", 200)}, [], H=460, title="Stream modes: pick what you need to see")
    D.flow("D5-02_v2", {"g": (14, 50, "graph.stream(version='v2')", "cyan", None, 280), "c": (66, 50, "{type, ns, data}", "green", "same shape in every mode", 280)}, [("g", "c", "cyan", "chunk")], H=300, title="v2 streaming: one uniform chunk shape")
    D.flow("D5-03_tokens", {"m": (14, 50, "model", "cyan", None, 130), "n": (46, 50, "node 'respond'", "blue", None, 190), "t": (82, 50, "token chunks", "green", "+ metadata: which node", 230)}, [("m", "n"), ("n", "t", "cyan", "stream")], H=300, title="Token streaming with stream_mode='messages'")
    D.scene("I5-02_radio", "Custom events are a progress radio from the kitchen", [("bolt", "Radio call", "get_stream_writer()", "send anything"), ("clock", "'Step 2 of 3'", "progress event", "not part of state"), ("person", "Caller", "stream_mode='custom'", "hears it live"), ("report", "Final dish", "state update", "the real result")], "State is the result. Custom events are the live commentary.")
    D.scene("I5-03_waiters", "Async is one waiter serving many tables while the kitchen works", [("waiter", "One waiter", "event loop", "never stands idle"), ("bowl", "Slow kitchen", "I/O wait", "LLM / DB / HTTP"), ("hands", "Many tables", "ainvoke × N", "overlap requests"), ("pause", "Waiter blocks", "time.sleep()", "everyone waits")], "async def nodes let waiting overlap. Blocking calls undo it.")
    D.flow("D5-04_async", {"r": (12, 22, "request 1", "blue", None, 150), "s": (12, 50, "request 2", "blue", None, 150), "t": (12, 78, "request 3", "blue", None, 150), "e": (55, 50, "event loop", "cyan", "ainvoke overlapped", 210), "o": (90, 50, "5 answers", "green", None, 150)},
        [("r", "e"), ("s", "e"), ("t", "e"), ("e", "o")], H=460, title="Async: waiting overlaps, work doesn't")
    D.flow("D5-05_api", {"c": (10, 50, "client", "pill", "green"), "a": (32, 50, "FastAPI", "cyan", "auth · validate · timeout", 220), "g": (62, 50, "compiled graph", "blue", "built ONCE", 200), "s": (90, 50, "SQLite saver", "violet", "per thread", 160)},
        [("c", "a", "cyan", "POST /chat"), ("a", "g"), ("g", "s")], H=340, title="Serving a graph: the shape of a production API")
    D.flow("D5-06_sse", {"c": (12, 50, "client", "pill", "green"), "a": (40, 50, "/chat/stream", "cyan", None, 190), "e": (82, 50, "data: {...}\\n\\n", "amber", "status · token · done", 250)}, [("c", "a"), ("a", "e", "amber", "SSE")], H=300, title="Server-sent events: one-way live updates over HTTP")
    D.flow("D5-07_checklist", {"a": (18, 28, "Auth", "green", "X-API-Key → 401", 190), "b": (50, 28, "Validation", "cyan", "bad input → 422", 200), "c": (82, 28, "Timeouts", "amber", "slow run → 504", 190),
        "d": (18, 72, "Compile once", "blue", "not per request", 200), "e": (50, 72, "Persistent saver", "violet", "survive restarts", 210), "f": (82, 72, "Config by env", "muted", "no secrets in code", 210)}, [], H=460, title="Production checklist for a graph API")

DAY = dict(n=5, dir="day_05", file="Streaming_Async_APIs", label="Day 5 · Streaming, Async & Production APIs", hero="D5-00_hero", slides=flat([
 title("LangGraph Masterclass · Day 5", "Streaming &\nAPIs", "Make agents feel fast, serve many users, and ship behind an API.", "3 hours  ·  Python  ·  LangGraph 1.2  ·  FastAPI", "Today moves from 'it works' to 'it serves'. Everything is offline-testable, including the API."),
 quiz("Warm-up recap", "Day 4 in three questions", [("The model chooses a tool using…", ["source", "name+docstring+schema", "logs", "state"]), ("Default ToolNode when a tool raises…", ["crashes", "retries", "ignores", "falls back"]), ("Supervisor's main benefit…", ["speed", "context isolation", "no LLM", "cost"])], "Answers: B, A, B."),
 img("Explain it like I'm five", "Streaming is a tap; invoke() waits for the whole bucket", "I5-01_tap", "Technically: stream() yields chunks as the graph runs; invoke() returns once at the end.", "Perceived latency matters more than total latency."),
 code("Code", "Stream state: values vs updates", "01_stream_modes.py:modes", [("version='v2' gives {type, ns, data} chunks.", "c"), ("values: the full state after each step.", "b"), ("updates: only what each node changed.", "g")], notes="Note: v2 is the verified streaming format in 1.2. Chunks are dicts with type, ns and data."),
 out("Run it", "Same run, different views", "python 01_stream_modes.py", "01_stream_modes.txt", [("values repeats the whole state.", "c"), ("updates shows only the diff, keyed by node.", "g"), ("tasks, checkpoints, debug add more detail.", "a")], "Pick the cheapest mode that answers your UI's question."),
 img("Concept", "The stream modes at a glance", "D5-01_modes", "Combine modes with a list: stream_mode=['custom','messages'].", "We will combine two in the API."),
 img("Concept", "v2: one chunk shape", "D5-02_v2", "invoke(version='v2') returns GraphOutput with .value and .interrupts.", "Contrast with v1 where shapes differ per mode. Experimental v3 stream_events exists; we do not rely on it."),
 code("Code", "Token streaming", "02_token_streaming.py:tokens", [("stream_mode='messages' yields token chunks.", "c"), ("metadata tells you which node produced them.", "b"), ("Skip empty chunks.", "a")], notes="With an offline scripted model the chunks are fixed; a live model streams real tokens."),
 out("Run it", "Tokens arrive in pieces", "python 02_token_streaming.py", "02_token_streaming.txt", [("9 chunks joined into one sentence.", "g"), ("node: respond — the source of the tokens.", "c")], "Deterministic offline."),
 img("Concept", "Where tokens come from", "D5-03_tokens", "The node calls a streaming model; LangGraph forwards the chunks.", "No special node code required."),
 img("Explain it like I'm five", "Custom events are a progress radio", "I5-02_radio", "Technically: get_stream_writer() emits events outside of state.", "Good for progress bars and status text."),
 code("Code", "Emit custom events", "03_custom_events.py:writer", [("write({...}) sends any JSON-able dict.", "c"), ("It does not change state.", "a"), ("Receive with stream_mode='custom'.", "g")], notes="Use for progress; do not smuggle results through events."),
 out("Run it", "Progress, then the result", "python 03_custom_events.py", "03_custom_events.txt", [("Three custom events, then the state update.", "g")], "Mixed modes show both."),
 mistakes("Common mistakes", "Streaming mistakes", [("Treating every chunk as final text", "Check chunk type and skip empty content"), ("Streaming everything with debug mode", "Choose the narrowest mode for your UI"), ("Putting progress into state", "Use custom events; keep state for results")], "Debug mode is for developers, not users."),
 img("Explain it like I'm five", "Async is one waiter serving many tables", "I5-03_waiters", "Technically: async nodes + ainvoke let I/O waits overlap.", "Key lesson: one blocking call blocks everyone."),
 code("Code", "Run many requests at once", "04_async_graph.py:gather", [("asyncio.gather runs N ainvoke calls together.", "c"), ("Nodes are async def and await their I/O.", "g")], notes="Measure: 5 overlapped requests finish in about one request's time."),
 out("Run it", "Overlap vs blocking", "python 04_async_graph.py", "04_async_graph.txt", [("5 requests overlapped: True.", "g"), ("time.sleep blocks the loop: serialised: True.", "r")], "The lab proves the claim by timing both versions."),
 debug("Debug demo", "Async that isn't async", "5 requests take 5× as long (serialised: True)", "A blocking call (time.sleep, requests.get, a sync DB driver) inside an async node holds the event loop.", "await asyncio.sleep(0.2)          # or an async client\n# wrap unavoidable blocking code: await asyncio.to_thread(fn)",
   "Lab 4 shows both variants with timings."),
 img("Concept", "Async overlap", "D5-04_async", "More concurrency per process, same hardware.", "Link to API throughput."),
 img("Concept", "Serving a graph", "D5-05_api", "Compile once at startup; keep per-request work small.", "Walk the four boxes."),
 code("Code", "Settings from the environment", "05_fastapi_app/settings.py:settings", [("Config comes from env vars, not code.", "c"), ("Defaults make labs run offline.", "g")], notes="Twelve-factor style."),
 code("Code", "Lifespan: one saver, one compiled graph", "05_fastapi_app/app.py:lifespan", [("AsyncSqliteSaver lives for the app's life.", "c"), ("Compile ONCE; reuse across requests.", "g")], notes="Compiling per request is a common performance bug."),
 code("Code", "POST /chat with a timeout", "05_fastapi_app/app.py:invoke[0:5]", [("check_key dependency enforces X-API-Key.", "g"), ("Pydantic models validate input (422).", "c")], notes="Auth + validation happen before the graph runs."),
 code("Code", "The graph call and its timeout", "05_fastapi_app/app.py:invoke[5:10]", [("wait_for bounds the run.", "a"), ("Timeout → HTTP 504, not a hung connection.", "r")], notes="Return clear HTTP errors."),
 code("Code", "Streaming endpoint (SSE)", "05_fastapi_app/app.py:sse[0:6]", [("astream with two modes: custom + messages.", "c")], notes="Each yielded string is one SSE event."),
 code("Code", "Format events as SSE", "05_fastapi_app/app.py:sse[6:12]", [("'data: {json}\\n\\n' is the SSE wire format.", "g"), ("A final 'done' event closes the story.", "a")], notes="Media type text/event-stream."),
 img("Concept", "Server-sent events", "D5-06_sse", "One-way, simple, works through most proxies.", "WebSockets when you need two-way."),
 out("Run it", "The API under test: auth, validation, chat, stream", "python 05_api_demo.py", "05_api_demo.txt", [("401 without key; 422 for bad input.", "a"), ("Two chats on one thread remember the name.", "g"), ("text/event-stream with status, token, done.", "c")], "The demo uses an in-process test client; no port needed."),
 img("Concept", "Production checklist", "D5-07_checklist", "Every item here is implemented in the lab app.", "Ask the room which they'd add: rate limits, metrics, CORS."),
 lab("Lab · 55 min", "Stream it, async it, serve it", ["Run all lab files", "Compare stream modes", "Prove async overlap", "Call the API; add a route (exercise)"], ["01_stream_modes.py", "02_token_streaming.py", "03_custom_events.py", "04_async_graph.py", "05_api_demo.py", "05_fastapi_app/"], ["pytest day_05 passes", "Streaming endpoint emits tokens", "Your new route returns 200"], "Blocker: running uvicorn from the wrong folder."),
 quiz("Knowledge check", "Four questions", [("Cheapest mode for per-node diffs?", ["values", "updates", "debug", "checkpoints"]), ("Progress events outside state use…", ["get_stream_writer", "reducers", "Send", "interrupt"]), ("time.sleep in an async node…", ["is fine", "blocks the loop", "streams", "retries"]), ("Compile the graph…", ["per request", "once at startup", "per thread", "never"])], "Answers: B, A, B, B."),
 recap("Recap", "What you can now do", ["Stream state, tokens and custom events", "Overlap requests with async", "Serve a graph with auth, validation, timeouts", "Stream over SSE"], "Day 6: testing,\nevaluation and\nsecurity", "Homework: the exercise and the quiz."),
]))


# --- Teaching plan v2 (docs/TEACHING_PLAN.md): 18 slides, one main lab; the web API moves to the optional track. Delete this block to restore the original deck. ---
_S = flat(DAY["slides"])
_K = lambda *ns: [_S[n - 1] for n in ns]
DAY["slides"] = [
 dict(_S[0], title="Long Runs &\nParallel Sweeps", notes="Today: watch a long run as it happens, and run many experiments at once. Serving a graph over HTTP is now an optional track (docs/OPTIONAL_TRACK.md)."),
 *_K(2, 3, 4, 5, 12, 13, 15, 16, 17, 18),
 code("Main lab", "One sweep job: wait on the cluster, simulate, fit, report progress", "08_placeholder", notes=""),
 code("Main lab", "Consume progress events while the sweep runs", "07_monte_carlo_sweep.py:stream",
      [("Two modes at once: custom for progress, values for the result.", "c"), ("A real UI would move a progress bar here.", "g")], notes="Same v2 chunk shape as this morning: type, ns, data."),
 out("Run it", "40 runs overlap, and precision grows with signal", "python 07_monte_carlo_sweep.py", "07_monte_carlo_sweep.txt",
     [("All 40 progress events arrived.", "g"), ("Runs overlapped while they waited on the cluster.", "c"), ("Weak sources: the quick fit is biased (pull +1.7).", "r")], "Ask why the bias appears at low counts: the log of a small Poisson count is skewed."),
 concept("Concept", "Async overlaps waiting, not computing", [("Waiting on a cluster, a disk or an API: async helps.", "g"), ("Heavy numpy on your laptop: async does not help.", "r"), ("For CPU work use vectorised numpy or several processes.", "c"), ("Measure; don't assume.", "a")],
         notes="Many physics students will expect async to speed up their simulations. Show the numbers."),
 lab("Main lab · 75 min", "A Monte Carlo sweep with live progress", ["Run 07_monte_carlo_sweep.py", "Change CLUSTER_WAIT_S and compare timings", "Add strengths 2 and 5 counts/s: what happens to the bias?", "Plot fitted vs true half-life with error bars"],
     ["labs/07_monte_carlo_sweep.py"], ["pytest day_05 -q passes", "You can explain why the runs overlap", "You can explain the low-count bias"],
     "The FastAPI service (lab 05) and its exercise are the optional web track."),
 quiz("Check for understanding", "Three questions", [("Which stream mode shows only what each node changed?", ["values", "updates", "messages", "debug"]),
      ("Your async sweep is no faster. First check…", ["the GPU", "for a blocking call like time.sleep", "the model", "the reducer"]), ("Async helps most when the work is…", ["CPU-heavy", "mostly waiting", "small", "numeric"])], "Answers: B, B, B."),
 recap("Recap", "What you can now do", ["Choose a stream mode", "Report progress with get_stream_writer", "Run many graphs at once with gather", "Spot a blocking call in async code", "Run and summarise a parameter sweep"],
       "Day 6: prove it\nstill works —\ntests and evals", "Preview: tomorrow we prove the assistant gives the right answer, and catch a bug before it ships."),
]
_i = next(i for i, s in enumerate(DAY["slides"]) if s.get("ref") == "08_placeholder")
DAY["slides"][_i] = code("Main lab", "One sweep job: wait on the cluster, simulate, fit, report progress", "07_monte_carlo_sweep.py:run_one",
      [("await: other runs proceed while this one waits.", "g"), ("write(...) sends progress to the caller, not into state.", "c"), ("Each run returns one result; a reducer collects them.", "b")],
      notes="Same Send fan-out as Day 2, now with async nodes.")
