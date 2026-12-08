M = dict(
 title="Streaming, Async & Production APIs", minutes=[("Recap quiz & warm-up", 10), ("Block 1: stream modes, tokens, custom events", 45), ("Break", 10), ("Block 2: async and FastAPI serving", 45), ("Lab", 55), ("Assignment, recap, preview", 10), ("Buffer", 5)],
 prereq="Days 1–4; basic familiarity with HTTP and async/await helps.",
 objectives=["Choose a stream mode (values, updates, messages, custom, checkpoints, tasks, debug).", "Consume version='v2' chunks {type, ns, data}.", "Emit progress with get_stream_writer.", "Run graphs asynchronously with ainvoke/astream and prove overlap.", "Serve a graph with FastAPI: auth, validation, timeouts, SSE streaming."],
 misconceptions=[("Async makes any code concurrent.", "Only awaiting I/O overlaps; a blocking call (time.sleep) in an async node blocks everyone."), ("Stream everything with debug.", "Debug is for developers; choose the narrowest mode."), ("Compile the graph per request.", "Compile once at startup and reuse.")],
 troubleshooting=[("401 from the API", "Send the X-API-Key header matching API_KEY."), ("422 Unprocessable Entity", "Request body fails Pydantic validation; check field names."), ("Stream yields nothing", "Check stream_mode and skip empty chunk content.")],
 glossary=[("stream_mode", "Which kinds of events a streaming run yields."), ("v2 chunk", "A dict with type, ns and data."), ("Custom event", "A dict emitted via get_stream_writer, outside state."), ("ainvoke/astream", "Async variants of invoke/stream."), ("SSE", "Server-sent events: one-way text/event-stream over HTTP."), ("Lifespan", "FastAPI startup/shutdown hook used to create the saver and graph once.")],
 assignment="Add a route to the FastAPI app that returns the thread's message history (exercise 1: last-reply route). Add tests for auth, validation and success.",
 labs=["01_stream_modes.py", "02_token_streaming.py", "03_custom_events.py", "04_async_graph.py", "05_api_demo.py", "05_fastapi_app/"])
Q = dict(
 mcq=[("Which mode gives only what each node changed?", ["values", "updates", "debug", "tasks"], 1, "updates is keyed by node."),
  ("Token streaming uses stream_mode…", ["messages", "values", "checkpoints", "custom"], 0, "messages yields LLM token chunks."),
  ("get_stream_writer is for…", ["Custom progress events", "Tokens", "Checkpoints", "State"], 0, "Events outside state."),
  ("A v2 stream chunk has keys…", ["type, ns, data", "node, state", "id, text", "mode only"], 0, "Uniform shape across modes."),
  ("time.sleep in an async node…", ["Is fine", "Blocks the event loop", "Streams", "Retries"], 1, "Use await asyncio.sleep or to_thread."),
  ("Compile the graph…", ["Per request", "Once at startup", "Per thread", "Never"], 1, "Reuse across requests."),
  ("Missing/invalid API key should return…", ["200", "401", "422", "504"], 1, "Auth failure."),
  ("SSE media type is…", ["application/json", "text/event-stream", "text/html", "multipart/form-data"], 1, "text/event-stream.")],
 short=[("Why prefer updates over values for a UI?", "updates sends only the changed keys per node, which is smaller and tells the UI which step finished; values repeats the whole state.", ["smaller", "per-node info"]),
  ("Explain why async nodes help throughput.", "While one request awaits I/O, the event loop serves others, so waits overlap; CPU work and blocking calls do not benefit.", ["overlap waiting", "blocking exception"]),
  ("Name three production concerns the lab API addresses.", "Authentication (X-API-Key), input validation (422), timeouts (504), compile-once lifespan, persistent saver, env-based config.", ["any three correct"])],
 code=dict(code='async for c in graph.astream(inp, cfg, stream_mode=["custom", "messages"], version="v2"):\n    if c["type"] == "custom":\n        yield status(c["data"])', q="What are the two kinds of chunk handled and what does each carry?", a="'custom' chunks carry progress dicts emitted with get_stream_writer; 'messages' chunks carry (token chunk, metadata). The type key tells which."),
 debug=dict(code='async def node(state):\n    time.sleep(1)\n    return {"a": "x"}', q="Five concurrent requests take 5 seconds. Why? Fix it.", a="time.sleep blocks the event loop so requests serialise. Use await asyncio.sleep(1) or an async client, or await asyncio.to_thread(blocking_fn)."),
 practical=dict(task="Add a /chat/stream variant that streams only node-level progress (custom events) and a final answer, protected by an API key, with a request timeout.", rubric=[("Correct SSE format", 3), ("Auth and validation", 3), ("Timeout handling", 2), ("Tests", 2)]))
