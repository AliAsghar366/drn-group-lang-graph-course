"""The LangGraph application served by the API (offline model by default)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from langgraph.config import get_stream_writer
from langgraph.graph import END, START, MessagesState, StateGraph
from common import get_chat_model
from common.demo import tutor

model = get_chat_model(responder=tutor)

async def prepare(state: MessagesState) -> dict:
    get_stream_writer()({"status": "thinking"})
    return {}

async def respond(state: MessagesState) -> dict:
    return {"messages": [await model.ainvoke(state["messages"])]}

def build_graph(checkpointer):
    return (StateGraph(MessagesState).add_node("prepare", prepare).add_node("respond", respond)
            .add_edge(START, "prepare").add_edge("prepare", "respond").add_edge("respond", END)
            .compile(checkpointer=checkpointer))
