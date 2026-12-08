# Phase 1 — Validated Curriculum & Slide-by-Slide Map

Every topic in the brief maps to a verified API (see `01_API_VALIDATION.md`). Changes to the brief's topic list are
in §0. Slide-type codes and the per-day time budget are in §1; the 7 days follow; shared asset registry in §9.

## 0. Curriculum corrections (brief → validated)

| Brief says | Validated treatment |
|---|---|
| Supervisor patterns / agent handoffs | Taught via *official* patterns: subagents-as-tools and `Command(goto=…)` handoffs, hand-built. `langgraph-supervisor` = legacy note (F2) |
| Agent architecture / tool execution | Hand-built loop (`ToolNode`+`tools_condition`) → `langchain.agents.create_agent`. `create_react_agent` flagged **deprecated** (F1) |
| Human approval / interrupts | `interrupt()` + `Command(resume=…)`; static `interrupt_before` only as a debugging tool (F3) |
| "12-step sequence for EVERY major concept" | Applied in full to **5–6 headline concepts per day** (marked ★). Minor topics get the compressed 5-slide arc (Analogy → Concept → Code → Output → Check). 12 steps × ~40 topics would exceed 21 hours; this keeps the promise where it matters. |
| "Run every code example" | Offline fake-model mode is executed and verified; live-LLM and LangSmith upload paths are labelled untested (§5 of validation) |
| "Generate/obtain images" | All visuals are **original SVG diagrams/illustrations authored by me and rendered to PNG with Chromium** — exact, consistent, license-free. No stock photos, no external image-generation service (would send course content off-box and spend credits; ask first if you want it) |

## 1. Conventions

**Slide types:** `T` title/agenda · `A` analogy (ELI5) · `C` concept + technical definition · `D` architecture/flow diagram ·
`K` code (≤14 lines, syntax-coloured, native editable text) · `W` line-by-line walkthrough (progressive highlight) ·
`O` expected output · `R` real-world use · `M` common mistakes · `B` debugging demo · `Q` knowledge check ·
`X` student challenge · `L` lab brief · `S` recap/summary · `P` preview/bridge.
**★** = headline concept receiving the full 12-step arc: A → C(beginner) → D(visual) → C(definition) → D(architecture) → K → W → O → R → M → B → Q.

**Animation (python-pptx has no animation API):** reveals/highlights are done by **builds** — consecutive slides with an
identical frame where one element appears or one code line group is highlighted, plus the `fade` slide transition injected
into slide XML. Honest label: "progressive build slides", not PowerPoint timeline animations. Phase 2 decides whether
raw `<p:timing>` XML is worth the risk; default is no.

**Per-day time budget (180 min):** 10 recap/warm-up · 45 teaching block 1 · 10 break · 45 teaching block 2 · 55 lab · 10 assignment briefing + recap + preview · 5 buffer.
**Slide budget:** 28–32 per day (≈ 210 total), code slides ≤ 14 lines, one idea per slide.
Lab code on slides is **extracted from the lab files by marker comments** (`# --8<-- [start:name]`), so slide code can never drift from tested code.

---

## DAY 1 — LangGraph Architecture & Foundations
Lab: `day_01/labs/` — `01_hello_graph.py`, `02_state_schemas.py` (TypedDict vs Pydantic), `03_visualize.py`, `04_conversation_agent.py` (**lab: stateful conversational graph**)
Verified APIs: StateGraph, add_node/edge, START/END, compile, invoke/stream, MessagesState, add_messages, get_graph().draw_mermaid(), Pydantic state.

| # | Type | Slide | Visual | Code ref |
|--:|---|---|---|---|
| 1 | T | Course title + Day 1 | D1-00 hero: graph of glowing nodes | |
| 2 | T | Today's map & lab outcome | roadmap strip | |
| 3 | A | "A choose-your-own-adventure book vs. a straight scroll" | I1-01 illustration | |
| 4 | C | What is agentic AI (loop: perceive → decide → act → observe) | D1-01 agent loop | |
| 5 | C ★ | Chain vs graph: why linear pipelines break | D1-02 chain vs graph | |
| 6 | R | Where graph workflows win (retries, branching, human review) | D1-03 use-case cards | |
| 7 | D | LangGraph in the stack (LangGraph ↔ LangChain ↔ LangSmith) | D1-04 layer diagram | |
| 8 | A ★ | State = "a whiteboard everyone in the kitchen writes on" | I1-02 | |
| 9 | C | State definition; TypedDict schema | D1-05 state box | `02_state_schemas.py:typed` |
| 10 | K | TypedDict state | | `02_state_schemas.py:typed` |
| 11 | K | Same state as Pydantic (validation!) | | `02_state_schemas.py:pydantic` |
| 12 | O | TypedDict accepts bad data silently; Pydantic raises | terminal panel | captured output |
| 13 | M | Mistakes: returning whole state, mutating state in place | | |
| 14 | A ★ | Nodes = workers, edges = conveyor belts | I1-03 | |
| 15 | C | Node = function(state) → partial update; edge = ordering; START/END | D1-06 anatomy | |
| 16 | K | Build `hello_graph` (nodes + edges) | | `01_hello_graph.py:build` |
| 17 | W | Line-by-line (progressive highlight ×3 builds) | | `01_hello_graph.py:build` |
| 18 | D | Execution trace: state at each super-step | D1-07 state transition | |
| 19 | O | `invoke` result + `stream(stream_mode="updates")` | terminal | captured |
| 20 | A | Compile = "sealing the blueprint into a machine" | I1-04 | |
| 21 | C ★ | `compile()` does validation (unreachable nodes, missing edges); returns Pregel runnable | D1-08 | |
| 22 | B | Debug demo: forgot an edge → compile/runtime error and how to read it | terminal | `01_hello_graph.py:broken` |
| 23 | K | Visualise: `draw_mermaid()` | D1-09 rendered | `03_visualize.py` |
| 24 | C | Messages as state: `MessagesState`, `add_messages` (reducer preview) | D1-10 | |
| 25 | K | Conversation agent: model factory (offline fake / live env-selected) | | `04_conversation_agent.py:model` |
| 26 | K | Conversation agent: node + graph | | `04_conversation_agent.py:graph` |
| 27 | W | Walkthrough ×3 builds | | same |
| 28 | O | Two-turn conversation transcript (and why turn 2 forgets without a checkpointer → Day 3 hook) | terminal | captured |
| 29 | L | Lab brief: success criteria, files, expected output | checklist | |
| 30 | Q | Knowledge check (4 Qs) + challenge `X`: add a "profanity filter" node | | exercise 1 |
| 31 | S/P | Recap + preview of Day 2 | | |

## DAY 2 — Advanced Graph Construction & Control Flow
Lab: `day_02/labs/` — `01_conditional_routing.py`, `02_reducers.py`, `03_command_handoff.py`, `04_send_parallel.py`, `05_loops_termination.py`, `06_error_handling.py`, `07_research_workflow.py` (**lab: multi-path research workflow, routing + parallel**)
Verified: add_conditional_edges (+path map), Annotated reducers (`operator.add`, `add_messages`, custom), Command(update, goto), Send fan-out, `recursion_limit`, `GraphRecursionError`, `RetryPolicy`. **To probe in Phase 3/4:** custom reducer with `Overwrite`-style edge cases, `RetryPolicy` on a flaky node, error branching.

| # | Type | Slide | Visual | Code ref |
|--:|---|---|---|---|
| 1 | T | Day 2 title + recap quiz (3 Qs from Day 1) | D2-00 | |
| 2 | A ★ | Conditional edges = "a railway switch" | I2-01 | |
| 3 | C | `add_conditional_edges(src, fn, path_map)`; router returns node name / list / END | D2-01 | |
| 4 | K | Router function | | `01:router` |
| 5 | K | Wiring + `path_map` | | `01:graph` |
| 6 | W | Walkthrough builds | | `01` |
| 7 | O | Three inputs → three paths | D2-02 highlighted path + terminal | captured |
| 8 | M | Router returns an unknown name; typing the router with `Literal` | | |
| 9 | A ★ | Reducers = "a shared group chat vs. a notepad you erase" | I2-02 | |
| 10 | C | Default overwrite vs reducer; `Annotated[list, operator.add]`; why parallel branches *need* reducers | D2-03 | |
| 11 | K | `operator.add`, `add_messages`, custom `merge_unique` | | `02:reducers` |
| 12 | O | Two parallel writers with/without reducer (`InvalidUpdateError` vs merged) | terminal | captured |
| 13 | A ★ | Command = "a node that hands you a note saying *go to room 5*" | I2-03 | |
| 14 | C | `Command(update=, goto=)`; vs conditional edges; `Command.PARENT`; rule: don't also `add_edge` from that node | D2-04 | |
| 15 | K | Node returning `Command[Literal[...]]` | | `03:node` |
| 16 | O | Trace of a Command-driven route | D2-05 + terminal | captured |
| 17 | A ★ | Send = "a teacher handing each student their own worksheet" | I2-04 | |
| 18 | C | Map-reduce: `Send(node, private_state)` → parallel super-step → reducer join | D2-06 fan-out/fan-in | |
| 19 | K | Fan-out router + worker + reducer | | `04:send` |
| 20 | W | Walkthrough builds | | `04` |
| 21 | O | 3 topics researched "in parallel"; ordering note (parallel ≠ ordered) | terminal | captured |
| 22 | C | Loops & cycles; termination = condition + `recursion_limit`; `GraphRecursionError` | D2-07 loop with exit | |
| 23 | K | Refine-until-good loop with counter | | `05:loop` |
| 24 | B | Debug demo: infinite loop → hit recursion limit → fix | terminal | `05:broken` |
| 25 | C | Error handling: `RetryPolicy`, try/except → error-state routing, fallback node | D2-08 | |
| 26 | K | `add_node(..., retry_policy=RetryPolicy(max_attempts=3))` + fallback route | | `06` |
| 27 | O | Flaky node: 2 failures then success; permanent failure → fallback | terminal | captured |
| 28 | D | Lab architecture: plan → [web, papers, news] ∥ → synthesize → quality gate → (loop/END) | D2-09 | |
| 29 | L | Lab brief + expected output | checklist | `07` |
| 30 | Q/X | Knowledge check; challenge: add a "no results" branch | | exercise |
| 31 | S/P | Recap + preview of Day 3 | | |

## DAY 3 — Persistence, Memory & Human-in-the-Loop
Lab: `day_03/labs/` — `01_checkpointing.py`, `02_threads_state_history.py`, `03_sqlite_persistence.py`, `04_long_term_store.py`, `05_interrupt_approval.py`, `06_crash_recovery.py`, `07_approval_assistant.py` (**lab: persistent assistant that asks approval before sensitive ops**)
Verified: InMemorySaver, SqliteSaver, thread_id config, get_state/get_state_history, interrupt/Command(resume), InMemoryStore put/search, durability modes. **To probe in Phase 3:** `update_state(as_node=)`, time-travel replay `invoke(None, snapshot.config)`, `get_state().tasks`/interrupt payload, crash-resume across processes with SqliteSaver file, `Command(resume={id:…})` for parallel interrupts, `response_schema`.

| # | Type | Slide | Visual | Code ref |
|--:|---|---|---|---|
| 1 | T | Day 3 + recap quiz | D3-00 | |
| 2 | A ★ | **Checkpointing = a bookmark in a book** (the brief's exemplar, expanded to a video-game save slot) | I3-01 | |
| 3 | C | Checkpoint = snapshot of state after every super-step, saved by a checkpointer, keyed by `thread_id` | D3-01 | |
| 4 | D | Checkpointer architecture: graph → super-step → checkpointer → backend (Memory/SQLite/Postgres) | D3-02 | |
| 5 | K | `compile(checkpointer=InMemorySaver())` + config | | `01:build` |
| 6 | W | Walkthrough builds | | `01` |
| 7 | O | Turn 1 "I'm Ana" / Turn 2 "who am I?" → remembers; second thread → doesn't | terminal | captured |
| 8 | A | Thread ID = "a separate notebook per customer" | I3-02 | |
| 9 | C | Thread vs checkpoint vs super-step; `get_state`, `get_state_history` | D3-03 timeline | |
| 10 | K | Inspecting history | | `02` |
| 11 | O | History table (step, next, values) | terminal | captured |
| 12 | M | Mistakes: missing `thread_id`; reusing one thread for all users; InMemory ≠ durable | | |
| 13 | K | `SqliteSaver` persistence across processes | | `03` |
| 14 | A ★ | Short- vs long-term memory = "what you're saying now vs. what you wrote in your diary" | I3-03 | |
| 15 | C | Short-term = checkpointer, per thread. Long-term = **store**, cross-thread, namespaced | D3-04 memory systems | |
| 16 | K | `InMemoryStore.put/search`, namespace `(user_id, "prefs")`, store in node via signature | | `04` |
| 17 | O | New thread still knows user's preference | terminal | captured |
| 18 | R | Real-world: assistants with memory, support tickets, approvals | cards | |
| 19 | A ★ | Interrupt = "a pause button with a *please approve* sign" | I3-04 | |
| 20 | C | `interrupt(payload)` pauses, saves, returns to caller; `Command(resume=value)` becomes its return value | D3-05 pause/resume sequence | |
| 21 | K | Approval node | | `05:node` |
| 22 | K | Driving it: invoke → inspect `.interrupts` → resume | | `05:drive` |
| 23 | W | Walkthrough builds | | `05` |
| 24 | O | Approve path vs reject path | terminal | captured |
| 25 | M ★ | The re-run rule: code before `interrupt()` runs **again** on resume (duplicate email!), no bare try/except, stable ordering | D3-06 | |
| 26 | B | Debug demo: side effect duplicated → move after interrupt / make idempotent | terminal | `05:broken` |
| 27 | A/C ★ | Recovery: crash mid-run → restart process → resume from last checkpoint; `durability` sync/async/exit trade-off | D3-07 | `06` |
| 28 | O | Kill/restart demonstration output | terminal | captured |
| 29 | D | Lab architecture: classify → (safe → act) / (sensitive → approve → act) with SQLite thread | D3-08 | |
| 30 | L | Lab brief + expected output | checklist | `07` |
| 31 | Q/X | Knowledge check; challenge: approve-with-edits (resume with dict) | | exercise |
| 32 | S/P | Recap + preview of Day 4 | | |

## DAY 4 — Tool Calling & Multi-Agent Architectures
Lab: `day_04/labs/` — `01_tools.py`, `02_tool_loop_by_hand.py`, `03_create_agent.py`, `04_subgraph.py`, `05_handoffs_command.py`, `06_supervisor_subagents.py`, `07_research_team.py` (**lab: researcher + analyst + reviewer**)
Verified: `@tool`, `ToolNode`, `tools_condition`, `create_agent` (offline run verified), `Command` handoff. **To probe:** subgraph as node (shared keys) and wrapper node (different schema), checkpointer modes `None/True/False`, `ToolRuntime`, `ToolMessage` from `Command` in tools, `create_agent` middleware (`ToolCallLimitMiddleware`), structured tool errors.

| # | Type | Slide | Visual | Code ref |
|--:|---|---|---|---|
| 1 | T | Day 4 + recap quiz | D4-00 | |
| 2 | A ★ | Tools = "giving the brain hands" | I4-01 | |
| 3 | C | Python function → tool: name, docstring (becomes the description), typed args → JSON schema | D4-01 | |
| 4 | K | Two `@tool` functions | | `01` |
| 5 | C | Tool-calling protocol: model *requests*, **your code executes** | D4-02 sequence | |
| 6 | O | AIMessage with `tool_calls` → ToolMessage | terminal | captured |
| 7 | A ★ | Agent loop = "think → use tool → look → think again" | I4-02 | |
| 8 | D | Agent as a graph: `llm ⇄ tools` cycle, `tools_condition` | D4-03 | |
| 9 | K | Hand-built agent graph | | `02:graph` |
| 10 | W | Walkthrough builds | | `02` |
| 11 | O | Full message trace | terminal | captured |
| 12 | K | Same agent via `create_agent` (production shortcut) | | `03` |
| 13 | M | **Legacy callout:** `create_react_agent` deprecated; tool errors; unbounded tool loops; vague docstrings | | |
| 14 | B | Debug demo: tool raises → how errors surface and are handled | terminal | `02:broken` |
| 15 | A ★ | Subgraph = "a department with its own whiteboard inside the company" | I4-03 | |
| 16 | C | Subgraph as node: shared keys (pass compiled graph) vs different schema (wrapper node); checkpointer modes | D4-04 | |
| 17 | K | Both patterns | | `04` |
| 18 | O | Subgraph streaming with `subgraphs=True` | terminal | captured |
| 19 | A ★ | Supervisor = "a project manager who never writes code, only delegates" | I4-04 | |
| 20 | C | Multi-agent patterns (official): subagents-as-tools, handoffs, router, custom workflow. When *not* to use multi-agent | D4-05 comparison | |
| 21 | D | Supervisor architecture with specialists | D4-06 | |
| 22 | K | Handoff via `Command(goto=…, update=…)` | | `05` |
| 23 | K | Subagent wrapped as a tool | | `06` |
| 24 | O | Delegation trace | D4-07 + terminal | captured |
| 25 | C ★ | Context management: what each agent sees; state slicing; message trimming; private vs shared state | D4-08 | |
| 26 | M | Mistakes: shared state bloat, agents ping-ponging forever, no stop rule | | |
| 27 | D | Lab architecture: supervisor → researcher (tools) → analyst → reviewer → (revise loop / END) | D4-09 | |
| 28 | L | Lab brief + expected output | checklist | `07` |
| 29 | Q/X | Knowledge check; challenge: add a "fact-checker" specialist | | exercise |
| 30 | S/P | Recap + preview of Day 5 | | |

## DAY 5 — Streaming, Async & Deployment
Lab: `day_05/labs/` — `01_stream_modes.py`, `02_token_streaming.py`, `03_custom_events.py`, `04_async_graph.py`, `05_fastapi_app/` (`app.py`, `settings.py`, `test_client.py`) (**lab: expose graph via API, demonstrate execution**), `06_stream_events_v3_optional.py`
Verified: all 7 stream modes (4 executed), `messages` token chunks, `get_stream_writer` import. **To probe:** `custom` mode writer, `astream`/`ainvoke`, FastAPI `StreamingResponse` SSE with `astream`, `AsyncSqliteSaver` lifecycle in FastAPI lifespan, `pydantic-settings` (add dep), `stream_events` v3, running real uvicorn + httpx client in a test.

| # | Type | Slide | Visual | Code ref |
|--:|---|---|---|---|
| 1 | T | Day 5 + recap quiz | D5-00 | |
| 2 | A ★ | Streaming = "watching the chef cook vs. waiting for the whole meal" | I5-01 | |
| 3 | C | Why stream: perceived latency, progress, long agents | D5-01 timeline compare | |
| 4 | C | The 7 stream modes at a glance | D5-02 matrix | |
| 5 | K | `values` vs `updates` | | `01` |
| 6 | O | Same run, two modes side by side | terminal split | captured |
| 7 | K | `messages` mode: token streaming | | `02` |
| 8 | O | Token-by-token output | terminal | captured |
| 9 | K | `custom` mode with `get_stream_writer` (progress events) | | `03` |
| 10 | C | `tasks` / `checkpoints` / `debug` — for observability (need checkpointer) | D5-03 | |
| 11 | M | Mistakes: forgetting `version="v2"` shape, multi-mode tuple shape, buffering streams | | |
| 12 | A ★ | Async = "one waiter serving many tables" | I5-02 | |
| 13 | C | `async/await`, event loop, `ainvoke/astream`; sync nodes vs async nodes; Python <3.11 caveat | D5-04 | |
| 14 | K | Async graph, concurrent runs with `asyncio.gather` | | `04` |
| 15 | O | 5 requests concurrently, timing comparison (measured, not claimed) | terminal | captured |
| 16 | B | Debug demo: blocking call inside async node | terminal | `04:broken` |
| 17 | D | API architecture: client → FastAPI → graph → checkpointer/store → LLM | D5-05 | |
| 18 | K | Request/response models (Pydantic) + `/invoke` | | `05:app` |
| 19 | K | `/stream` Server-Sent Events | | `05:sse` |
| 20 | W | Walkthrough builds | | `05` |
| 21 | K | Lifespan: build graph once, shared checkpointer | | `05:lifespan` |
| 22 | C | Config management: env vars, `.env.example`, settings class, never hard-code secrets/model ids | D5-06 | `05:settings` |
| 23 | O | `curl` + httpx client output (live local server) | terminal | captured |
| 24 | D | Deployment architecture: container → API → Postgres/Redis → LLM; threads per user; auth | D5-07 | |
| 25 | R | Production checklist: timeouts, rate limits, idempotency, retries, health, versioning; LangGraph Platform/Agent Server named as the managed option (docs "Deployment") | checklist | |
| 26 | M | Mistakes: one global checkpointer thread, no auth, blocking handlers | | |
| 27 | L | Lab brief + expected output | checklist | `05` |
| 28 | Q/X | Knowledge check; challenge: add `/resume` endpoint for Day 3 approvals | | exercise |
| 29 | S/P | Recap + preview of Day 6 | | |

## DAY 6 — Testing, Evaluation, Observability & Security
Lab: `day_06/labs/` — `00_unreliable_agent.py` (deliberately flawed), `01_tracing.py`, `02_unit_tests/`, `03_integration_tests/`, `04_eval_dataset.py`, `05_regression.py`, `06_retry_and_validation.py`, `07_injection_defense.py`, `08_fix_the_agent.py` (**lab: test, trace, evaluate, improve**)
Verified: `RetryPolicy`, `compiled.nodes["x"].invoke`, pytest + fresh checkpointer pattern (docs). **To probe:** structured output validation (`with_structured_output` on a fake model / Pydantic), local tracer callback capturing runs w/o upload, `client.evaluate` offline w/ local dataset (needs key → may only be dry-run), `openevals`, tool-permission gating via state/Command, `update_state` for partial-run tests. **Cannot be executed here:** LangSmith upload.

| # | Type | Slide | Visual | Code ref |
|--:|---|---|---|---|
| 1 | T | Day 6 + recap quiz | D6-00 | |
| 2 | A ★ | Tracing = "a flight recorder / black box" | I6-01 | |
| 3 | C | Trace → runs → spans; what LangSmith captures; env vars `LANGSMITH_TRACING`, `LANGSMITH_API_KEY`, `LANGSMITH_PROJECT`; tags & metadata | D6-01 | |
| 4 | K | Enable tracing + tags/metadata | | `01` |
| 5 | D | Anatomy of a trace tree for our agent (illustrative mock, labelled) | D6-02 | |
| 6 | B | Debug workflow: reading a trace to find the failing node; local fallback tracer if no key | D6-03 | `01:local` |
| 7 | M | Mistakes: PII in traces (anonymizer), tracing in prod without sampling | | |
| 8 | A ★ | Testing = "taste the soup at each step, not only at the end" | I6-02 | |
| 9 | C | Test pyramid for agents: node unit tests → graph integration → eval | D6-04 | |
| 10 | K | Unit-test a single node (`compiled.nodes[...]`) with pytest | | `02` |
| 11 | K | Integration test: fresh checkpointer per test, scripted model | | `03` |
| 12 | O | `pytest` run output (real) | terminal | captured |
| 13 | A ★ | Evaluation = "a report card across many questions, not one pop quiz" | I6-03 | |
| 14 | C | Dataset (inputs/reference), target function, evaluators (code/heuristic/LLM-judge), experiment | D6-05 | |
| 15 | K | Local evaluation harness + `client.evaluate` shape | | `04` |
| 16 | C | Regression testing: pin a baseline score, fail CI if it drops. No invented benchmarks | D6-06 | `05` |
| 17 | O | Before/after score table from our own toy agent | table | captured |
| 18 | C | Retry strategy & failure recovery: RetryPolicy, backoff, fallbacks, circuit-breaker idea | D6-07 | |
| 19 | K | Structured output validation (Pydantic) + repair loop | | `06` |
| 20 | O | Invalid JSON → retry → valid | terminal | captured |
| 21 | A ★ | Prompt injection = "a stranger slipping a fake note into the boss's inbox" | I6-04 | |
| 22 | C | Direct vs indirect injection (retrieved web text!); trust boundaries; data ≠ instructions | D6-08 trust boundary | |
| 23 | D | Defence in depth: untrusted-content tagging, least-privilege tools, allowlists, human approval for sensitive tools | D6-09 | |
| 24 | K | Tool permission gate (allowlist per role, state-driven) | | `07` |
| 25 | O | Injected document tries `delete_file` → blocked + logged | terminal | captured |
| 26 | M | Mistakes: "just tell the model to ignore it" is not a control; secrets in prompts | | |
| 27 | D | Lab: the unreliable agent's 5 planted faults and the improvement loop | D6-10 | `00`,`08` |
| 28 | L | Lab brief + expected output (score ↑, tests green) | checklist | `08` |
| 29 | Q/X | Knowledge check; challenge: add a regression case for a new bug | | exercise |
| 30 | S/P | Recap + capstone briefing | | |

## DAY 7 — Capstone: Autonomous AI Research & Intelligence System
Repo: `day_07_capstone/` (installable package `research_system/`, `tests/`, `evals/`, `api/`, `docs/`, `fixtures/`).
Graph: **plan → fan-out retrieve (Wikipedia, arXiv, Crossref; `Send`) → verify evidence → analyse → draft → QA gate → (revise loop ≤N) → human approval (`interrupt`) → final report**, SQLite checkpointer + store memory, `astream` over FastAPI SSE, scripted-model offline mode + live mode, eval set + regression gate.
Evidence integrity: state keeps `evidence: list[Evidence]` (source URL, retrieved_at, quoted text — **only from retrieval tools**) separate from `analysis`/`claims` (model-authored); each claim must cite evidence ids; the verifier rejects uncited claims; the report renders the two with different labels.
**To probe/build in Phase 6:** retrieval tools against real endpoints with fixtures, fixture recorder, claim↔evidence verifier, full graph tests.

| # | Type | Slide | Visual | Code ref |
|--:|---|---|---|---|
| 1 | T | Capstone title, rubric weights (50% of grade), timeline | D7-00 | |
| 2 | C | Requirements & acceptance criteria (the 12 competencies checklist) | checklist | |
| 3 | D | **System architecture (hero diagram)** | D7-01 | |
| 4 | D | Graph topology with node roles & routes | D7-02 | |
| 5 | D | State schema map: evidence vs analysis separation | D7-03 | `state.py` |
| 6 | K | State + reducers | | `state.py` |
| 7 | K | Retrieval tools (Wikipedia / arXiv / Crossref) | | `tools/` |
| 8 | K | Planner → `Send` fan-out | | `graph.py:fanout` |
| 9 | K | Verifier: claims must cite evidence | | `nodes/verify.py` |
| 10 | K | QA gate & revise loop with cap | | `nodes/qa.py` |
| 11 | K | Human approval interrupt | | `nodes/approve.py` |
| 12 | K | Persistence & memory (SQLite + store for user prefs/prior topics) | | `memory.py` |
| 13 | D | Streaming + API sequence | D7-04 | `api/` |
| 14 | O | Live-run transcript (offline scripted mode, captured) | terminal | captured |
| 15 | O | Sample generated report (evidence vs analysis rendering) | report mock from real run | captured |
| 16 | D | Observability view: trace tree of a capstone run (labelled illustrative unless real trace available) | D7-05 | |
| 17 | C | Evaluation design: dataset, metrics (citation coverage, groundedness heuristics, structure), regression gate | D7-06 | `evals/` |
| 18 | C | Error handling & failure matrix (source down, empty results, bad JSON, rejected approval) | D7-07 | |
| 19 | C | Security review: injection via retrieved text, tool allowlist, secrets | D7-08 | |
| 20 | C | Deployment & run guide (`docker`-optional, env, commands) | D7-09 | |
| 21 | C | Student build plan: 3 milestones across the 3 hours | timeline | |
| 22 | C | Demo script & technical-evaluation rubric (arch 20 / correctness 20 / HITL+persistence 15 / eval+tracing 15 / security+errors 15 / demo+docs 15) | rubric | |
| 23 | X | Stretch goals (extra source, cost budget, Postgres) | | |
| 24 | S | Course wrap-up: 7-day map, next steps | D7-10 | |

---

## 8. Day-by-day "12-step" coverage check (★ concepts)
D1: agentic loop, chain-vs-graph, state, nodes/edges, compile · D2: conditional edges, reducers, Command, Send, loops(+termination), errors ·
D3: checkpointing, thread IDs, memory short/long, interrupt/resume, recovery · D4: tools, agent loop, subgraph, supervisor, context mgmt ·
D5: streaming, async, API, config/deployment · D6: tracing, testing, evaluation, injection/permissions · D7: integration.

## 9. Shared visual asset registry (original SVG → PNG, one design system)
~75 assets: 7 hero images (`D*-00`), ~48 diagrams (`D<day>-NN`), ~22 conceptual illustrations (`I<day>-NN`, ELI5 analogies). Each is authored once as an SVG
using the shared palette/icon set, rendered at 2× PNG for PPTX and kept as SVG source in `assets/src/`. IDs in the tables above are the canonical filenames.
