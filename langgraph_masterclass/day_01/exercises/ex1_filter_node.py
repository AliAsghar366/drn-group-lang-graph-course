"""Exercise 1 — add a 'filter' node.

Goal: before the chat node runs, a `filter` node checks the last human message.
  * if it contains a banned word ("darn", "heck"): answer "Please keep it polite." and skip the model
  * otherwise continue to `chat`
Hint: add_conditional_edges is Day 2 — for today, let `filter` write a flag into state
      and make the `chat` node return the polite reply when the flag is set.
"""
from langgraph.graph import MessagesState

class State(MessagesState):
    blocked: bool          # TODO: set by the filter node

BANNED = {"darn", "heck"}

def filter_node(state: State) -> dict:
    # TODO: look at state["messages"][-1].content and return {"blocked": True/False}
    raise NotImplementedError
