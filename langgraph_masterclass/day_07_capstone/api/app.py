"""Capstone API. POST /research/stream (SSE, pauses for approval) -> POST /research/{id}/decision -> GET /research/{id}.
Env: CHECKPOINT_DB (default :memory:), API_KEY (optional), RESEARCH_SOURCES_MODE, LLM_MODE."""
import json, os, uuid
from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import StreamingResponse
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from langgraph.store.memory import InMemoryStore
from langgraph.types import Command
from pydantic import BaseModel, Field
from research_system.graph import build_graph
from research_system.state import initial_state

class StartRequest(BaseModel):
    question: str = Field(min_length=5, max_length=500)
    user_id: str = Field(default="student", max_length=64)
    thread_id: str | None = None

class Decision(BaseModel):
    approved: bool

def create_app(db: str | None = None, api_key: str | None = None, search_fn=None, **models) -> FastAPI:
    db = db or os.getenv("CHECKPOINT_DB", ":memory:"); api_key = api_key if api_key is not None else (os.getenv("API_KEY") or None)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        async with AsyncSqliteSaver.from_conn_string(db) as saver:
            app.state.graph = build_graph(saver, InMemoryStore(), search_fn, **models); yield

    app = FastAPI(title="Autonomous Research System", lifespan=lifespan)
    def auth(x_api_key: str | None = Header(default=None)):
        if api_key and x_api_key != api_key: raise HTTPException(401, "invalid or missing X-API-Key")
    cfg = lambda t: {"configurable": {"thread_id": t}}
    sse = lambda d: f"data: {json.dumps(d)}\n\n"

    @app.get("/health")
    async def health(): return {"status": "ok"}

    @app.post("/research/stream", dependencies=[Depends(auth)])
    async def start(req: StartRequest):
        tid = req.thread_id or f"r-{uuid.uuid4().hex[:8]}"
        async def events():
            yield sse({"type": "started", "thread_id": tid})
            async for c in app.state.graph.astream(initial_state(req.question, req.user_id), cfg(tid), stream_mode=["custom", "updates"], version="v2"):
                if c["type"] == "custom": yield sse({"type": "status", **c["data"]})
                else:
                    for node in c["data"]:
                        if node != "__interrupt__": yield sse({"type": "node_done", "node": node})
            snap = await app.state.graph.aget_state(cfg(tid))
            if snap.next:
                yield sse({"type": "approval_required", "thread_id": tid, **snap.tasks[0].interrupts[0].value})
            else:
                yield sse({"type": "done", "status": snap.values.get("status")})
        return StreamingResponse(events(), media_type="text/event-stream")

    @app.post("/research/{thread_id}/decision", dependencies=[Depends(auth)])
    async def decide(thread_id: str, d: Decision):
        snap = await app.state.graph.aget_state(cfg(thread_id))
        if not snap.next: raise HTTPException(409, "this thread is not waiting for approval")
        out = await app.state.graph.ainvoke(Command(resume=d.approved), cfg(thread_id))
        return {"thread_id": thread_id, "status": out["status"], "final": out["final"]}

    @app.get("/research/{thread_id}", dependencies=[Depends(auth)])
    async def get(thread_id: str):
        snap = await app.state.graph.aget_state(cfg(thread_id))
        if not snap.values: raise HTTPException(404, "unknown thread")
        v = snap.values
        return {"thread_id": thread_id, "waiting_for_approval": bool(snap.next), "status": v.get("status"), "qa": v.get("qa"),
                "evidence": len(v.get("evidence", [])), "trail": v.get("trail", [])}
    return app

app = create_app()
