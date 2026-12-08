"""SOLUTION — GET /threads/{thread_id}/last."""
from fastapi import Depends, FastAPI, Header, HTTPException

def add_last_route(app: FastAPI, api_key: str | None):
    def check_key(x_api_key: str | None = Header(default=None)):
        if api_key and x_api_key != api_key:
            raise HTTPException(401, "invalid or missing X-API-Key")

    @app.get("/threads/{thread_id}/last", dependencies=[Depends(check_key)])
    async def last(thread_id: str):
        state = await app.state.graph.aget_state({"configurable": {"thread_id": thread_id}})
        msgs = [m for m in state.values.get("messages", []) if m.type == "ai"]
        if not msgs:
            raise HTTPException(404, "no reply yet")
        return {"reply": msgs[-1].content}
