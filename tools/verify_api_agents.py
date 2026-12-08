import warnings, inspect, typing, asyncio
warnings.simplefilter("always")
from langgraph.types import Durability, RetryPolicy, CachePolicy
print("Durability:", typing.get_args(Durability) if hasattr(Durability,'__args__') else Durability)
print("RetryPolicy fields:", inspect.signature(RetryPolicy))
import langgraph.prebuilt as pb
src = inspect.getsource(pb.create_react_agent)[:900]
print("create_react_agent deprecation marker:", "deprecated" in src.lower(), "|", [l.strip() for l in src.splitlines() if 'eprecat' in l][:3])
print("create_react_agent __doc__ head:", (pb.create_react_agent.__doc__ or "")[:200].replace("\n"," "))

# Offline model with tool calls
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel, FakeMessagesListChatModel
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.tools import tool
@tool
def add(a: int, b: int) -> int:
    """Add two integers."""
    return a + b
class ToolFake(FakeMessagesListChatModel):
    def bind_tools(self, tools, **kw): return self
m = ToolFake(responses=[AIMessage(content="", tool_calls=[{"name":"add","args":{"a":2,"b":3},"id":"c1"}]), AIMessage(content="The answer is 5.")])
from langchain.agents import create_agent
agent = create_agent(m, tools=[add])
out = agent.invoke({"messages":[HumanMessage("2+3?")]})
print("create_agent offline:", [type(x).__name__ for x in out["messages"]], out["messages"][-1].content)

# token streaming offline
from langgraph.graph import StateGraph, MessagesState, START, END
gm = GenericFakeChatModel(messages=iter([AIMessage(content="hello brave new world")]))
g = StateGraph(MessagesState).add_node("llm", lambda s: {"messages":[gm.invoke(s["messages"])]}).add_edge(START,"llm").add_edge("llm",END).compile()
toks=[c["data"][0].content for c in g.stream({"messages":[HumanMessage("hi")]}, stream_mode="messages", version="v2")]
print("messages-mode chunks:", toks)

# async
async def run():
    r = await g.ainvoke({"messages":[HumanMessage("x")]}) if False else None
asyncio.run(run())
# pydantic state
from pydantic import BaseModel
class PS(BaseModel): n:int=0
pg = StateGraph(PS).add_node("a", lambda s: {"n": s.n+1}).add_edge(START,"a").add_edge("a",END).compile()
print("pydantic state result:", pg.invoke({"n":1}))
