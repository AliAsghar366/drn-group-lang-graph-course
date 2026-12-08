"""FastAPI service around a LangGraph app: /health, /chat, /chat/stream (SSE), /threads/{id}."""
import asyncio, json
from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from pydantic import BaseModel, Field
from graph import build_graph
from settings import Settings

# --8<-- [start:models]
class ChatRequest(BaseModel):
    thread_id: str = Field(min_length=1, max_length=100)     # one conversation = one thread
    message: str = Field(min_length=1, max_length=2000)      # validated at the edge, before the graph runs

class ChatResponse(BaseModel):
    thread_id: str
    reply: str
# --8<-- [end:models]

def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()

    # --8<-- [start:lifespan]
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        async with AsyncSqliteSaver.from_conn_string(settings.checkpoint_db) as saver:   # one saver for the app's life
            app.state.graph = build_graph(saver)                                       # compile ONCE, reuse per request
            yield
    # --8<-- [end:lifespan]

    app = FastAPI(title="LangGraph Masterclass API", lifespan=lifespan)

    def check_key(x_api_key: str | None = Header(default=None)):
        if settings.api_key and x_api_key != settings.api_key:
            raise HTTPException(401, "invalid or missing X-API-Key")

    cfg = lambda tid: {"configurable": {"thread_id": tid}}

    @app.get("/health")
    async def health():
        return {"status": "ok", "llm_mode": settings.llm_mode}

    # --8<-- [start:invoke]
    @app.post("/chat", response_model=ChatResponse, dependencies=[Depends(check_key)])
    async def chat(req: ChatRequest):
        graph = app.state.graph
        try:
            out = await asyncio.wait_for(graph.ainvoke({"messages": [HumanMessage(req.message)]}, cfg(req.thread_id)),
                                         timeout=settings.request_timeout_s)
        except asyncio.TimeoutError:
            raise HTTPException(504, "graph run timed out")
        return ChatResponse(thread_id=req.thread_id, reply=out["messages"][-1].content)
    # --8<-- [end:invoke]

    # --8<-- [start:sse]
    @app.post("/chat/stream", dependencies=[Depends(check_key)])
    async def chat_stream(req: ChatRequest):
        graph = app.state.graph
        async def events():
            async for c in graph.astream({"messages": [HumanMessage(req.message)]}, cfg(req.thread_id),
                                         stream_mode=["custom", "messages"], version="v2"):
                if c["type"] == "custom":
                    yield f"data: {json.dumps({'type': 'status', **c['data']})}\n\n"
                elif c["data"][0].content:
                    yield f"data: {json.dumps({'type': 'token', 'text': c['data'][0].content})}\n\n"
            yield f"data: {json.dumps({'type': 'done'})}\n\n"
        return StreamingResponse(events(), media_type="text/event-stream")
    # --8<-- [end:sse]

    @app.get("/threads/{thread_id}", dependencies=[Depends(check_key)])
    async def thread(thread_id: str):
        state = await app.state.graph.aget_state(cfg(thread_id))
        return {"thread_id": thread_id, "messages": [{"role": m.type, "content": m.content} for m in state.values.get("messages", [])]}

    return app

app = create_app()
