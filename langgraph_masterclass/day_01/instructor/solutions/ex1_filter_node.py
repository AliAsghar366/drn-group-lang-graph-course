"""SOLUTION — Exercise 1: filter node (flag-in-state version)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
import importlib.util
from langchain_core.messages import AIMessage
from langgraph.graph import END, START, MessagesState, StateGraph

spec = importlib.util.spec_from_file_location("lab4", pathlib.Path(__file__).resolve().parents[2] / "labs/04_conversation_agent.py")
lab4 = importlib.util.module_from_spec(spec); spec.loader.exec_module(lab4)

class State(MessagesState):
    blocked: bool

BANNED = {"darn", "heck"}

def filter_node(state: State) -> dict:
    words = set(state["messages"][-1].content.lower().split())
    return {"blocked": bool(words & BANNED)}

def chat(state: State) -> dict:
    if state.get("blocked"):
        return {"messages": [AIMessage("Please keep it polite.")]}
    return {"messages": [lab4.model.invoke(state["messages"])]}

graph = (StateGraph(State).add_node("filter", filter_node).add_node("chat", chat)
         .add_edge(START, "filter").add_edge("filter", "chat").add_edge("chat", END).compile())
