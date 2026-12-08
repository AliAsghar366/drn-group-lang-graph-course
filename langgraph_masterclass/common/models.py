"""Model factory used by every lab.

* offline (default): ScriptedChatModel — deterministic, no network, no API key. Used by all tests.
* live: set LLM_MODE=live, LLM_MODEL=<model id>, optional LLM_PROVIDER, plus your provider's API key env var.
  The graph code is identical in both modes; only this factory changes.
"""
import os
from typing import Any, Callable, Iterator, List, Optional

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, AIMessageChunk, BaseMessage
from langchain_core.outputs import ChatGeneration, ChatGenerationChunk, ChatResult


class ScriptedChatModel(BaseChatModel):
    """A chat model whose replies come from a script (list) or a responder function.

    responder(messages) -> str | AIMessage.  Supports tool calls (return an AIMessage with tool_calls),
    bind_tools (a no-op, the script decides) and token streaming (word by word).
    """
    responses: List[Any] = []
    responder: Optional[Callable[[List[BaseMessage]], Any]] = None
    cursor: int = 0

    @property
    def _llm_type(self) -> str:
        return "scripted"

    def _next(self, messages: List[BaseMessage]) -> AIMessage:
        if self.responder is not None:
            out = self.responder(messages)
        else:
            out = self.responses[min(self.cursor, len(self.responses) - 1)]
            self.cursor += 1
        return out if isinstance(out, AIMessage) else AIMessage(content=str(out))

    def _generate(self, messages, stop=None, run_manager=None, **kwargs) -> ChatResult:
        return ChatResult(generations=[ChatGeneration(message=self._next(messages))])

    def _stream(self, messages, stop=None, run_manager=None, **kwargs) -> Iterator[ChatGenerationChunk]:
        msg = self._next(messages)
        if msg.tool_calls:
            yield ChatGenerationChunk(message=AIMessageChunk(content=msg.content, tool_calls=msg.tool_calls,
                                      tool_call_chunks=[{"name": t["name"], "args": __import__("json").dumps(t["args"]), "id": t["id"], "index": i}
                                                        for i, t in enumerate(msg.tool_calls)]))
            return
        words = str(msg.content).split(" ")
        for i, w in enumerate(words):
            tok = w if i == len(words) - 1 else w + " "
            chunk = ChatGenerationChunk(message=AIMessageChunk(content=tok))
            if run_manager:
                run_manager.on_llm_new_token(tok, chunk=chunk)
            yield chunk

    def bind_tools(self, tools, **kwargs):  # the script decides when to call tools
        return self


def get_chat_model(responder: Optional[Callable] = None, responses: Optional[list] = None) -> BaseChatModel:
    """Offline scripted model by default; real model when LLM_MODE=live."""
    if os.getenv("LLM_MODE", "offline").lower() == "live":
        from langchain.chat_models import init_chat_model
        model = os.environ["LLM_MODEL"]            # never hard-coded: you choose the model id
        provider = os.getenv("LLM_PROVIDER") or None
        return init_chat_model(model, model_provider=provider)
    return ScriptedChatModel(responder=responder, responses=responses or [])
