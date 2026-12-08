"""Day 5 · Lab 5 — Serve the graph with FastAPI and call it over real HTTP.
Starts uvicorn as a subprocess on a free port, then uses httpx.  Run: python 05_api_demo.py"""
import json, os, socket, subprocess, sys, time, pathlib
import httpx

APP_DIR = pathlib.Path(__file__).parent / "05_fastapi_app"

def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0)); return s.getsockname()[1]

def main() -> None:
    port = free_port(); base = f"http://127.0.0.1:{port}"
    env = {**os.environ, "API_KEY": "demo-secret", "CHECKPOINT_DB": ":memory:"}
    server = subprocess.Popen([sys.executable, "-m", "uvicorn", "app:app", "--port", str(port), "--log-level", "warning"],
                              cwd=APP_DIR, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(100):
            try: httpx.get(base + "/health", timeout=1); break
            except httpx.TransportError: time.sleep(0.1)
        # --8<-- [start:client]
        H = {"X-API-Key": "demo-secret"}
        print("health        :", httpx.get(base + "/health").json())
        print("no api key    :", httpx.post(base + "/chat", json={"thread_id": "t", "message": "hi"}).status_code)
        print("bad input     :", httpx.post(base + "/chat", json={"thread_id": "t", "message": ""}, headers=H).status_code)
        print("chat #1       :", httpx.post(base + "/chat", json={"thread_id": "ana", "message": "Hi, my name is Ana"}, headers=H).json()["reply"])
        print("chat #2       :", httpx.post(base + "/chat", json={"thread_id": "ana", "message": "What is my name?"}, headers=H).json()["reply"])
        # --8<-- [end:client]
        events = []
        with httpx.stream("POST", base + "/chat/stream", json={"thread_id": "ana", "message": "What is my name?"}, headers=H) as r:
            print("stream content-type:", r.headers["content-type"].split(";")[0])
            for line in r.iter_lines():
                if line.startswith("data: "): events.append(json.loads(line[6:]))
        print("stream events :", [e["type"] for e in events][:3], "...", events[-1]["type"])
        print("streamed text :", "".join(e["text"] for e in events if e["type"] == "token"))
        print("thread history:", [m["role"] for m in httpx.get(base + "/threads/ana", headers=H).json()["messages"]])
    finally:
        server.terminate(); server.wait(timeout=10)

if __name__ == "__main__":
    main()
