"""Day 3 · Lab 4 — Long-term memory with a Store (shared across threads).  Run: python 04_long_term_store.py"""
import re
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.store.base import BaseStore
from langgraph.store.memory import InMemoryStore

# --8<-- [start:node]
def remember_and_reply(state: MessagesState, config: RunnableConfig, *, store: BaseStore) -> dict:
    user = config["configurable"]["user_id"]
    ns = (user, "prefs")                                        # namespace = folder for this user's memories
    text = state["messages"][-1].content
    if (m := re.search(r"i like (\w+)", text, re.I)):
        store.put(ns, "favourite", {"value": m.group(1)})       # WRITE long-term memory
        return {"messages": [AIMessage(f"Noted: you like {m.group(1)}.")]}
    item = store.get(ns, "favourite")                           # READ it back, from any thread
    return {"messages": [AIMessage(f"You like {item.value['value']}." if item else "I don't know your tastes yet.")]}
# --8<-- [end:node]

store = InMemoryStore()
graph = (StateGraph(MessagesState).add_node("n", remember_and_reply).add_edge(START, "n").add_edge("n", END)
         .compile(checkpointer=InMemorySaver(), store=store))

def say(text, thread, user="ana"):
    cfg = {"configurable": {"thread_id": thread, "user_id": user}}
    return graph.invoke({"messages": [HumanMessage(text)]}, cfg)["messages"][-1].content

def main() -> None:
    print("thread 1 :", say("I like jazz", "thread-1"))
    print("thread 2 :", say("What do I like?", "thread-2"))          # different thread, same user
    print("other user:", say("What do I like?", "thread-3", user="bob"))
    print("raw store :", [(i.key, i.value) for i in store.search(("ana", "prefs"))])

if __name__ == "__main__":
    main()
