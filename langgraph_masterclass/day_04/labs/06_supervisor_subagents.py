"""Day 4 · Lab 6 — Supervisor pattern: a main agent that calls subagents AS TOOLS.  Run: python 06_supervisor_subagents.py"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from common import get_chat_model
from common.demo import tool_caller

FACTS = {"langgraph": "LangGraph models agent workflows as graphs.", "checkpoint": "A checkpoint saves state after each step."}

@tool
def lookup(topic: str) -> str:
    """Look up a short fact about a topic."""
    return FACTS.get(topic.lower(), "no fact found")

# --8<-- [start:subagent]
researcher = create_agent(
    get_chat_model(responder=tool_caller("lookup", {"topic": "langgraph"}, lambda t: f"Finding: {t}")),
    tools=[lookup], system_prompt="You are a researcher. Use lookup, then report.")

@tool("ask_researcher", description="Delegate a research question to the researcher agent.")
def ask_researcher(query: str) -> str:
    result = researcher.invoke({"messages": [HumanMessage(query)]})     # a whole agent behind one tool
    return result["messages"][-1].content                               # only the final answer crosses over
# --8<-- [end:subagent]

# --8<-- [start:supervisor]
supervisor = create_agent(
    get_chat_model(responder=tool_caller("ask_researcher", {"query": "What is LangGraph?"}, lambda t: f"Summary for the user -> {t}")),
    tools=[ask_researcher], system_prompt="You are a manager. Delegate research; never answer from memory.")
# --8<-- [end:supervisor]

def main() -> None:
    out = supervisor.invoke({"messages": [HumanMessage("Tell me about LangGraph")]})
    for m in out["messages"]:
        print(f"{m.type:>5}: {str(m.content)[:70]!r}", [c["name"] for c in getattr(m, "tool_calls", [])] or "")
    print("supervisor never saw the researcher's inner messages:", all("lookup" not in str(m.content) for m in out["messages"]))

if __name__ == "__main__":
    main()
