"""Day 3 · Lab 1 — Checkpointing: a bookmark per conversation.  Run: python 01_checkpointing.py"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph
from common import get_chat_model
from common.demo import tutor

model = get_chat_model(responder=tutor)

def chat(state: MessagesState) -> dict:
    return {"messages": [model.invoke(state["messages"])]}

# --8<-- [start:build]
checkpointer = InMemorySaver()
graph = (StateGraph(MessagesState).add_node("chat", chat)
         .add_edge(START, "chat").add_edge("chat", END)
         .compile(checkpointer=checkpointer))          # <- the only change from Day 1
# --8<-- [end:build]

def say(text: str, thread: str) -> str:
    # --8<-- [start:say]
    config = {"configurable": {"thread_id": thread}}   # the thread id = which bookmark to use
    out = graph.invoke({"messages": [HumanMessage(text)]}, config)
    # --8<-- [end:say]
    return out["messages"][-1].content

def main() -> None:
    print("thread ana  :", say("Hi, my name is Ana", "ana"))
    print("thread ana  :", say("What is my name?", "ana"))
    print("thread bob  :", say("What is my name?", "bob"))

if __name__ == "__main__":
    main()
