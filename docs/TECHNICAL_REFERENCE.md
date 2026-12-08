# Technical Reference (cheat sheet)

Versions used: LangGraph 1.2.25 · langgraph-checkpoint-sqlite 3.1.3 · LangChain 1.5.2 · langchain-core 1.9.2 · LangSmith 0.16.10 · FastAPI 0.165.2 · Pydantic 2.14.4 · Python 3.11+.
APIs below were each exercised by a tested lab. For anything else, read the official docs (docs.langchain.com, github.com/langchain-ai/langgraph) — APIs change between releases.

## Graph basics
```python
from langgraph.graph import StateGraph, START, END, MessagesState
g = StateGraph(State).add_node("a", fn).add_edge(START, "a").add_edge("a", END)
app = g.compile(checkpointer=None, store=None)
app.invoke(input, config); app.stream(input, config, stream_mode="updates", version="v2")
app.get_graph().draw_mermaid()
```
Node: `fn(state) -> dict` (partial update). Pydantic state: nodes receive an object.

## Reducers
`Annotated[list[str], operator.add]` appends. Custom: `Annotated[list, my_fn(left, right)]`. Two writers on a plain key in one step → `InvalidUpdateError`.

## Routing & parallel
- `g.add_conditional_edges("src", router, path_map_or_list)`; router returns a label/node name (an unmapped label raises `KeyError`).
- `Command(update={...}, goto="node")` (annotate return `Command[Literal[...]]`).
- `Send("worker", {...})` returned from a conditional edge → one task each.
- `graph.invoke(x, {"recursion_limit": N})` → `GraphRecursionError`.
- `RetryPolicy(max_attempts=3, retry_on=(TimeoutError,))` on `add_node(..., retry_policy=...)`.

## Persistence & memory
```python
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.sqlite import SqliteSaver           # async: langgraph.checkpoint.sqlite.aio.AsyncSqliteSaver
cfg = {"configurable": {"thread_id": "t1"}}
app.get_state(cfg); list(app.get_state_history(cfg)); app.update_state(cfg, {...})
app.invoke(None, cfg, durability="sync")                       # sync | async | exit
from langgraph.store.memory import InMemoryStore               # inject with `*, store: BaseStore` in a node
store.put(("user", "prefs"), "key", {...}); store.get(ns, key); store.search(ns)
```
## Human-in-the-loop
```python
from langgraph.types import interrupt, Command
answer = interrupt({"question": "..."})        # pauses (needs a checkpointer)
app.invoke(Command(resume=True), cfg)          # resumes — the node re-runs from the top
```
## Tools & agents
`@tool` (docstring + type hints = schema) · `ToolNode(tools, handle_tool_errors=True)` inside a graph · `tools_condition` · `from langchain.agents import create_agent` (`create_react_agent` is deprecated).

## Streaming
`stream_mode`: `values | updates | messages | custom | checkpoints | tasks | debug`, or a list. `version="v2"` chunks are `{type, ns, data}`. `get_stream_writer()` for custom events. Async: `ainvoke`, `astream`.

## Testing & evaluation
Unit-test nodes via `app.nodes[name].invoke(state)`; script the model; `RunCollectorCallbackHandler` for local traces; custom evaluators + baseline gate (Day 6 `eval_harness.py`).

## Compile-time and run-time errors seen in the course
| Error | Meaning |
|---|---|
| `ValueError: Found edge ending at unknown node` | typo in add_edge |
| `InvalidUpdateError` | parallel writers on a key with no reducer |
| `GraphRecursionError` | loop hit `recursion_limit` |
| `KeyError: '<label>'` | router label missing from path map |
| ToolNode "Missing required config key" | ToolNode used outside a graph |
| `ValidationError` | Pydantic state/output invalid |
