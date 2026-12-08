"""Day 4 · Lab 2 — The agent loop, built by hand: llm <-> tools.  Run: python 02_tool_loop_by_hand.py"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition
from common import get_chat_model
from common.demo import tool_caller

@tool
def add(a: int, b: int) -> int:
    """Add two integers and return the sum."""
    return a + b

@tool
def explode(reason: str) -> str:
    """A tool that always fails (for the debugging demo)."""
    raise RuntimeError(f"boom: {reason}")

tools = [add, explode]

def build(model, handle_errors=False):
    # --8<-- [start:graph]
    llm = model.bind_tools(tools)
    def call_llm(state: MessagesState) -> dict:
        return {"messages": [llm.invoke(state["messages"])]}

    return (StateGraph(MessagesState)
            .add_node("llm", call_llm)
            .add_node("tools", ToolNode(tools, handle_tool_errors=handle_errors))
            .add_edge(START, "llm")
            .add_conditional_edges("llm", tools_condition)     # tool_calls present? -> "tools", else END
            .add_edge("tools", "llm")                          # the loop: look at the result, think again
            .compile())
    # --8<-- [end:graph]

def show(out):
    for m in out["messages"]:
        extra = f" tool_calls={[(c['name'], c['args']) for c in m.tool_calls]}" if getattr(m, "tool_calls", None) else ""
        print(f"  {m.type:>5}: {str(m.content)[:60]!r}{extra}")

def main() -> None:
    g = build(get_chat_model(responder=tool_caller("add", {"a": 2, "b": 3}, lambda t: f"2 + 3 = {t}")))
    print("happy path:"); show(g.invoke({"messages": [HumanMessage("What is 2 + 3?")]}))
    broken = lambda flag: build(get_chat_model(responder=tool_caller("explode", {"reason": "demo"}, lambda t: f"The tool said: {t[:34]}")), flag)
    try:
        broken(False).invoke({"messages": [HumanMessage("Please explode")]})
    except RuntimeError as e:
        print("tool raises, default ToolNode -> the whole run crashes:", e)
    # --8<-- [start:fix]
    print("with handle_tool_errors=True -> the error becomes a ToolMessage the model can react to:")
    # --8<-- [end:fix]
    show(broken(True).invoke({"messages": [HumanMessage("Please explode")]}))

if __name__ == "__main__":
    main()
