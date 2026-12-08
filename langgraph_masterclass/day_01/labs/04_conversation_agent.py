"""Day 1 · Lab 4 — A conversational graph (offline by default).  Run: python 04_conversation_agent.py

Set LLM_MODE=live LLM_MODEL=<id> to use a real model; the graph code does not change.
"""
import re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from langchain_core.messages import HumanMessage
from langgraph.graph import END, START, MessagesState, StateGraph
from common import get_chat_model


def tutor(messages) -> str:
    """Offline stand-in for an LLM: answers from the messages it is shown."""
    last = messages[-1].content.lower()
    if "what is my name" in last:
        for m in messages:
            hit = re.search(r"my name is (\w+)", str(m.content), re.I)
            if hit:
                return f"Your name is {hit.group(1)}."
        return "I don't know your name yet."
    hit = re.search(r"my name is (\w+)", last)
    return f"Nice to meet you, {hit.group(1).title()}!" if hit else "Tell me more."


# --8<-- [start:model]
model = get_chat_model(responder=tutor)     # offline script, or a real model if LLM_MODE=live
# --8<-- [end:model]


# --8<-- [start:graph]
def chat(state: MessagesState) -> dict:
    return {"messages": [model.invoke(state["messages"])]}   # add_messages appends the reply


graph = (StateGraph(MessagesState)
         .add_node("chat", chat)
         .add_edge(START, "chat")
         .add_edge("chat", END)
         .compile())
# --8<-- [end:graph]


def main() -> None:
    # --8<-- [start:run]
    out = graph.invoke({"messages": [HumanMessage("Hi, my name is Ana")]})
    history = out["messages"]                       # state carries the whole conversation
    history.append(HumanMessage("What is my name?"))
    out = graph.invoke({"messages": history})       # we hand the history back in
    for m in out["messages"]:
        print(f"{m.type:>5}: {m.content}")
    # --8<-- [end:run]
    fresh = graph.invoke({"messages": [HumanMessage("What is my name?")]})
    print("fresh invoke (no history):", fresh["messages"][-1].content)


if __name__ == "__main__":
    main()
