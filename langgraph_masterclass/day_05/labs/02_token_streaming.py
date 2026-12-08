"""Day 5 · Lab 2 — Token streaming with stream_mode='messages'.  Run: python 02_token_streaming.py"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from langchain_core.messages import HumanMessage
from langgraph.graph import END, START, MessagesState, StateGraph
from common import get_chat_model

model = get_chat_model(responses=["Streaming shows progress while the model is still thinking"])

def respond(state: MessagesState) -> dict:
    return {"messages": [model.invoke(state["messages"])]}

graph = StateGraph(MessagesState).add_node("respond", respond).add_edge(START, "respond").add_edge("respond", END).compile()

def main() -> None:
    # --8<-- [start:tokens]
    tokens = []
    for chunk in graph.stream({"messages": [HumanMessage("hi")]}, stream_mode="messages", version="v2"):
        message_chunk, metadata = chunk["data"]              # (token chunk, which node produced it)
        if message_chunk.content:
            tokens.append(message_chunk.content)
    # --8<-- [end:tokens]
    print("tokens :", [t for t in tokens][:4], "...")
    print("count  :", len(tokens), "chunks")
    print("joined :", "".join(tokens))
    print("node   :", metadata["langgraph_node"])

if __name__ == "__main__":
    main()
