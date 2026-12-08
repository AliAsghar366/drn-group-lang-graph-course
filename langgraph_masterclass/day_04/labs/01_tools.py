"""Day 4 · Lab 1 — Python functions as tools.  Run: python 01_tools.py"""
import json
from langchain_core.messages import AIMessage
from langchain_core.tools import tool
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode

# --8<-- [start:tools]
@tool
def add(a: int, b: int) -> int:
    """Add two integers and return the sum."""      # the docstring is what the model reads!
    return a + b

@tool
def word_count(text: str) -> int:
    """Count the words in a piece of text."""
    return len(text.split())
# --8<-- [end:tools]

def main() -> None:
    # --8<-- [start:schema]
    print("name       :", add.name)
    print("description:", add.description)
    print("schema     :", json.dumps(add.args_schema.model_json_schema()["properties"]))
    # --8<-- [end:schema]
    print("direct call:", add.invoke({"a": 2, "b": 3}))
    # --8<-- [start:toolnode]
    request = AIMessage(content="", tool_calls=[{"name": "add", "args": {"a": 2, "b": 3}, "id": "c1"},
                                                {"name": "word_count", "args": {"text": "graphs are fun"}, "id": "c2"}])
    runner = StateGraph(MessagesState).add_node("tools", ToolNode([add, word_count])).add_edge(START, "tools").compile()
    out = runner.invoke({"messages": [request]})            # YOUR code executes the requested calls
    out["messages"] = out["messages"][1:]                   # drop the request, keep the tool results
    for m in out["messages"]:
        print(f"{m.type}: {m.name} -> {m.content}  (answers call {m.tool_call_id})")
    # --8<-- [end:toolnode]

if __name__ == "__main__":
    main()
