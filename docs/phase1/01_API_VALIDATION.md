# Phase 1 — API Validation Report

Validated 2026-12-08 against the official docs (docs.langchain.com/oss/python/…) **and** by executing probes
against the packages installed from PyPI (`tools/verify_api_core.py`, `tools/verify_api_agents.py`).
Docs tell us what is *recommended*; the probes tell us what *actually runs*. Only items marked ✅ may be taught as fact.

## 1. Pinned versions (installed and probed)

| Package | Version | Role |
|---|---|---|
| Python | 3.13 here; `langgraph` requires `>=3.10`; **course targets 3.11+** (docs: async on <3.11 needs manual config passing) | runtime |
| langgraph | 1.2.25 | core |
| langgraph-checkpoint / -sqlite | 4.3.2 / 3.1.3 | persistence |
| langgraph-prebuilt | 1.1.3 | `ToolNode`, `tools_condition` |
| langchain / langchain-core | 1.5.2 / 1.9.2 | `create_agent`, messages, tools |
| langchain-anthropic | 1.9.0 | optional live LLM |
| langsmith | 0.16.10 | tracing / evals |
| fastapi / uvicorn / httpx | 0.165.2 / 0.56.0 / 0.29.0 | Day 5 API |
| pytest / pytest-asyncio | 9.2.0 / 1.5.0 | Day 6 tests |
| pydantic | 2.14.4 | schemas |

Exact pins go in each day's `requirements.txt` at Phase 3; re-check on the day the labs are frozen.

## 2. Verified by execution ✅

| Topic | Evidence |
|---|---|
| `StateGraph`, `add_node/edge`, `START/END`, `compile()`, `invoke` | basic 2-node graph ran, reducer `Annotated[list, operator.add]` accumulated |
| TypedDict state ✅, **Pydantic `BaseModel` state** ✅ | both compiled and ran |
| `invoke(..., version="v2")` → `GraphOutput` (`.value`, `.interrupts`) | printed `GraphOutput`; v1 still returns dict with `__interrupt__` key |
| `stream(stream_mode=…, version="v2")` chunks `{type, ns, data}` | `updates`, `values`, `tasks`, `debug` all emitted |
| `stream_mode="messages"` token chunks | fake model streamed `hello`,` `,`brave`… per token |
| `interrupt()` + `Command(resume=…)` + `get_state().next` | paused at node `ask`, resumed, final state correct |
| `Command(update=, goto=)` with `Command[Literal[...]]` return annotation | routed `r → b` |
| `Send` fan-out via `add_conditional_edges` | `['a','b'] → ['A','B']` |
| `InMemorySaver`, `MemorySaver` (alias), `SqliteSaver`, `AsyncSqliteSaver` import, `get_state_history` | 3 checkpoints for a 1-node run |
| `InMemoryStore.put/search` | round-trip OK |
| `durability=` on `invoke/stream`; values `'sync' \| 'async' \| 'exit'` | read from `langgraph.types.Durability` |
| `RetryPolicy(initial_interval, backoff_factor, max_interval, max_attempts, jitter, retry_on)` | signature inspected |
| `GraphRecursionError`; `get_stream_writer`; `Runtime` / `context_schema` imports | import OK |
| `ToolNode`, `tools_condition` from `langgraph.prebuilt` | import OK |
| `langchain.agents.create_agent` + `@tool`, with an offline fake model | Human→AI(tool_call)→Tool→AI sequence executed |
| `get_graph().draw_mermaid()` | works with no extras. `draw_ascii()` needs `grandalf` |
| `init_chat_model` import | OK (live call not tested: no key) |

## 3. Course-changing findings

| # | Finding | Consequence for the curriculum |
|---|---|---|
| F1 | `langgraph.prebuilt.create_react_agent` is **deprecated** (`@deprecated`, `LangGraphDeprecatedSinceV10`; docstring points to `create_agent`) | Never teach it as the way. Day 4 builds the agent loop by hand (`ToolNode` + `tools_condition`) to explain internals, then shows `create_agent` as the production shortcut. A "legacy API" callout shows `create_react_agent` so students recognise old tutorials. |
| F2 | `langgraph-supervisor` is "no longer actively maintained" (docs, subagents page); not installed | Supervisor taught as the **official patterns**: *subagents-as-tools* and *handoffs via `Command(goto=…)`*, hand-built in `StateGraph`. Package is mentioned only as a legacy note. |
| F3 | Docs say `interrupt_before/after` are debugging breakpoints, "not recommended for human-in-the-loop" | HITL is taught with `interrupt()` + `Command(resume=…)`. Static breakpoints appear only in Day 6 debugging. |
| F4 | `version="v2"` streaming/invoke needs langgraph ≥1.1; v1 is still the default; dict-style access on `GraphOutput` is deprecated | Labs pass `version="v2"` explicitly and use `.value/.interrupts`. A sidebar shows the v1 shape. |
| F5 | `stream_events(version="v3")` + `langgraph.stream.UpdatesTransformer` exist in the install but are newer, less documented | Day 5 **optional extension only**, labelled "newer API"; core streaming uses `stream/astream` modes. Must be run before it goes on a slide. |
| F6 | Documented stream modes: `values, updates, messages, custom, checkpoints, tasks, debug` (7) | Day 5 teaches all 7; `checkpoints`/`tasks` need a checkpointer. |
| F7 | `interrupt(value, response_schema=…)` needs langgraph ≥1.2.12 | Allowed (pin ≥1.2.25) but flagged "recent". Probe before use. |
| F8 | `interrupt()` rules: node **re-runs from the top on resume** (side effects before it repeat); no bare `try/except` around it; no `while True` + `interrupt` in one node | Core Day 3 "common mistakes" + debugging demo. Sensitive action must come *after* the interrupt, or be idempotent. |
| F9 | Subgraph checkpointer modes: `None` (per-invocation, inherits parent), `True` (per-thread), `False` (no interrupts/durability); per-thread subgraphs don't support parallel tool calls | Day 4 subgraph lesson. |
| F10 | Docs example model string is `claude-sonnet-4-6`; the system knows newer ids | **Never hard-code a model id.** `LLM_MODEL` env var, no default that I can't verify. |
| F11 | Default recursion limit ≈ 10,000 super-steps (docs, 1.1.4+) | Loops lesson sets `recursion_limit` explicitly and demonstrates `GraphRecursionError`. |
| F12 | `DeltaChannel` (checkpointer optimisation) is beta, ≥1.2 | Mention only; do not build on it. |

## 4. NOT verified (do not teach as fact until closed)

| Item | Why open | How to close (phase) |
|---|---|---|
| `LANGSMITH_AGENT_ID` / `LANGSMITH_AGENT_ENVIRONMENT` env vars | One docs page says to set them; the quickstart doesn't; unknown if required | Use only `LANGSMITH_TRACING` + `LANGSMITH_API_KEY` (+`LANGSMITH_PROJECT`); re-read the docs in Phase 6 prep |
| `LANGCHAIN_TRACING_V2` status | not mentioned on pages read | Don't use; mention "older tutorials use it" only after confirming |
| LangSmith **pytest integration** (`@pytest.mark.langsmith`) | no docs page found showing it; `langsmith.testing` not confirmed | Day 6 default = plain pytest + our own eval harness + `client.evaluate` (documented). Check `docs.langchain.com/oss/python/langchain/test/evals` first |
| `openevals` package API | only seen in quickstart text | install + probe in Phase 6 prep |
| `update_state` full signature, `get_state_history` ordering | summary-level only | Probe in Phase 3 (Day 3 lab) |
| `ToolRuntime`, `context_schema`/`Runtime` usage inside nodes | imported, not executed | Probe when Day 2/4 labs are written |
| Postgres checkpointer | needs a server | Show as reference snippet only, marked "not executed in lab" |
| Real-LLM behaviour, real LangSmith traces | **no API keys in this environment** | See §5 |

## 5. Testing honesty constraints

* No `ANTHROPIC_API_KEY`/`OPENAI_API_KEY`/`LANGSMITH_API_KEY` exist here. Therefore:
  * Every lab ships an **offline deterministic mode** (scripted fake chat models) — these are the paths I can and will execute and report as tested.
  * The **live-LLM mode** is the same graph with a different model factory; I will test that it constructs and that the wiring is identical, but **I cannot claim live outputs were run.** Slide "expected output" for live mode will be labelled *illustrative*, offline-mode output labelled *captured*.
  * LangSmith tracing: config + local tracer code can be tested; actual trace upload cannot.
* Outbound HTTPS to Wikipedia REST, arXiv API, Crossref, PyPI and docs.langchain.com returned 200 from here, so capstone retrieval can run for real; tests use recorded fixtures so they stay deterministic.
