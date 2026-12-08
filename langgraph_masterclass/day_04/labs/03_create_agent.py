"""Day 4 · Lab 3 — The production shortcut: langchain.agents.create_agent.  Run: python 03_create_agent.py"""
import sys, pathlib, warnings
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from common import get_chat_model
from common.demo import tool_caller

@tool
def add(a: int, b: int) -> int:
    """Add two integers and return the sum."""
    return a + b

def main() -> None:
    # --8<-- [start:agent]
    model = get_chat_model(responder=tool_caller("add", {"a": 2, "b": 3}, lambda t: f"The sum is {t}."))
    agent = create_agent(model, tools=[add], system_prompt="You are a careful calculator.")
    out = agent.invoke({"messages": [HumanMessage("What is 2 + 3?")]})
    # --8<-- [end:agent]
    print([m.type for m in out["messages"]], "->", out["messages"][-1].content)
    print("same loop as Lab 2? nodes:", sorted(n for n in agent.get_graph().nodes if not n.startswith("__")))
    # legacy callout: the old helper still imports but is deprecated
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        from langgraph.prebuilt import create_react_agent
        create_react_agent(model, tools=[add])
    print("create_react_agent emits a deprecation warning:", any("deprecat" in str(x.message).lower() for x in w))

if __name__ == "__main__":
    main()
