import warnings, inspect, operator, sys
from typing import Annotated, Literal
from typing_extensions import TypedDict
results = []
def check(name, fn):
    try:
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            out = fn()
        dep = [str(x.message)[:140] for x in w if issubclass(x.category, DeprecationWarning)]
        results.append((name, "OK", out, dep))
    except Exception as e:
        results.append((name, "FAIL", f"{type(e).__name__}: {str(e)[:200]}", []))

from langgraph.graph import StateGraph, START, END, MessagesState
from langgraph.types import Command, Send, interrupt, StreamWriter
from langgraph.checkpoint.memory import InMemorySaver, MemorySaver
from langgraph.store.memory import InMemoryStore

class S(TypedDict):
    n: int
    log: Annotated[list[str], operator.add]
def a(s): return {"n": s["n"]+1, "log": ["a"]}
def b(s): return {"log": ["b"]}
g = StateGraph(S).add_node("a",a).add_node("b",b).add_edge(START,"a").add_edge("a","b").add_edge("b",END).compile()

check("invoke basic", lambda: g.invoke({"n":0,"log":[]}))
check("invoke v2 -> GraphOutput", lambda: (lambda r:(type(r).__name__, r.value))(g.invoke({"n":0,"log":[]}, version="v2")))
check("stream updates v2", lambda: list(g.stream({"n":0,"log":[]}, stream_mode="updates", version="v2")))
check("stream modes multi v2", lambda: [c["type"] for c in g.stream({"n":0,"log":[]}, stream_mode=["updates","values","debug","tasks"], version="v2")] )
check("draw_mermaid", lambda: g.get_graph().draw_mermaid()[:60])
check("draw_ascii", lambda: g.get_graph().draw_ascii()[:40])
try:
    import grandalf
except Exception as e: results.append(("grandalf (ascii dep)","MISSING",str(e),[]))

# interrupt + resume
def ask(s):
    ans = interrupt("approve?")
    return {"log":[f"ans={ans}"]}
ig = StateGraph(S).add_node("ask",ask).add_edge(START,"ask").add_edge("ask",END).compile(checkpointer=InMemorySaver())
cfg={"configurable":{"thread_id":"t1"}}
def hitl():
    r1 = ig.invoke({"n":0,"log":[]}, cfg, version="v2")
    snap = ig.get_state(cfg)
    r2 = ig.invoke(Command(resume=True), cfg, version="v2")
    return {"interrupts":[i.value for i in r1.interrupts], "next":snap.next, "final":r2.value}
check("interrupt/resume v2", hitl)
def hitl_v1():
    cfg2={"configurable":{"thread_id":"t2"}}
    r1 = ig.invoke({"n":0,"log":[]}, cfg2)
    return list(r1.keys())
check("interrupt v1 result keys", hitl_v1)

# Command goto + Send
def router(s) -> Command[Literal["b"]]: return Command(update={"log":["r"]}, goto="b")
cg = StateGraph(S).add_node("r",router).add_node("b",b).add_edge(START,"r").add_edge("b",END).compile()
check("Command goto", lambda: cg.invoke({"n":0,"log":[]}))
class M(TypedDict):
    items: list[str]; out: Annotated[list[str], operator.add]
def fan(s): return [Send("w",{"x":i}) for i in s["items"]]
def w(s): return {"out":[s["x"].upper()]}
sg = StateGraph(M).add_node("w",w).add_conditional_edges(START,fan,["w"]).add_edge("w",END).compile()
check("Send fan-out", lambda: sg.invoke({"items":["a","b"],"out":[]}))

# sqlite
def sqlite_chk():
    from langgraph.checkpoint.sqlite import SqliteSaver
    import sqlite3
    conn = sqlite3.connect(":memory:", check_same_thread=False)
    gg = StateGraph(S).add_node("a",a).add_edge(START,"a").add_edge("a",END).compile(checkpointer=SqliteSaver(conn))
    gg.invoke({"n":0,"log":[]},{"configurable":{"thread_id":"x"}})
    return len(list(gg.get_state_history({"configurable":{"thread_id":"x"}})))
check("SqliteSaver", sqlite_chk)
def async_sqlite():
    from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
    return "import ok"
check("AsyncSqliteSaver import", async_sqlite)

# prebuilt / agents
def cra():
    from langgraph.prebuilt import create_react_agent
    return "import ok"
check("langgraph.prebuilt.create_react_agent", cra)
def tn():
    from langgraph.prebuilt import ToolNode, tools_condition
    return "ToolNode+tools_condition ok"
check("ToolNode/tools_condition", tn)
def ca():
    from langchain.agents import create_agent
    return str(inspect.signature(create_agent))[:200]
check("langchain.agents.create_agent", ca)
def lc_msgs():
    from langchain.messages import HumanMessage, AIMessage, ToolMessage
    from langchain.tools import tool, ToolRuntime
    return "ok"
check("langchain.messages / tools", lc_msgs)
def sup():
    import langgraph_supervisor
    return "installed"
check("langgraph_supervisor", sup)

# streaming v3 + stream_writer
def v3():
    from langgraph.stream import UpdatesTransformer
    return hasattr(g,"stream_events")
check("stream_events v3", v3)
def sw():
    from langgraph.config import get_stream_writer
    return "ok"
check("get_stream_writer", sw)
def rt():
    from langgraph.runtime import Runtime
    return "ok"
check("Runtime", rt)
check("compile durability param", lambda: [p for p in inspect.signature(g.invoke).parameters])
check("stream params", lambda: [p for p in inspect.signature(g.stream).parameters])
check("compile params", lambda: [p for p in inspect.signature(StateGraph(S).compile).parameters])
check("RetryPolicy/CachePolicy", lambda: __import__("langgraph.types",fromlist=["x"]).RetryPolicy.__dataclass_fields__.keys().__repr__())
check("recursion error", lambda: __import__("langgraph.errors",fromlist=["x"]).GraphRecursionError.__name__)
check("store put/search", lambda: (lambda st:(st.put(("u","m"),"k",{"v":1}), st.search(("u","m"))[0].value))(InMemoryStore())[1])
check("Python requires", lambda: __import__("importlib.metadata",fromlist=["x"]).metadata("langgraph")["Requires-Python"])
check("pydantic state", lambda: (lambda: __import__("pydantic"))() and __import__("langgraph").__name__)

for n,s,o,d in results:
    print(f"[{s:7}] {n}: {o}" + (f"   DEPRECATION: {d}" if d else ""))
