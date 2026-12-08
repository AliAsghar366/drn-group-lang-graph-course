"""Small offline helpers shared by labs (deterministic stand-ins for an LLM)."""
import re

def tutor(messages) -> str:
    """Answers 'what is my name' from the messages it is shown; otherwise greets."""
    last = str(messages[-1].content).lower()
    names = [m.group(1) for x in messages if (m := re.search(r"my name is (\w+)", str(x.content), re.I))]
    if "what is my name" in last:
        return f"Your name is {names[-1]}." if names else "I don't know your name yet."
    if names and "my name is" in last:
        return f"Nice to meet you, {names[-1].title()}!"
    return "Tell me more."


from langchain_core.messages import AIMessage, ToolMessage

def tool_caller(tool_name: str, args: dict, answer=lambda tool_text: f"Result: {tool_text}"):
    """Responder: first turn -> request the tool; after the ToolMessage arrives -> answer from it."""
    def respond(messages):
        if isinstance(messages[-1], ToolMessage):
            return AIMessage(content=answer(messages[-1].content))
        return AIMessage(content="", tool_calls=[{"name": tool_name, "args": args, "id": "call_1"}])
    return respond
