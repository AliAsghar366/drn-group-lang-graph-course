"""Day 2 · Lab 6 — Error handling: retries and fallbacks.  Run: python 06_error_handling.py"""
from typing import Literal
from typing_extensions import TypedDict
from langgraph.graph import END, START, StateGraph
from langgraph.types import RetryPolicy


class Flaky(Exception):
    """A transient failure (think: HTTP 503)."""

class State(TypedDict):
    result: str
    error: str


class Service:
    def __init__(self, fail_times: int): self.fail_times, self.calls = fail_times, 0
    def call(self) -> str:
        self.calls += 1
        if self.calls <= self.fail_times: raise Flaky(f"attempt {self.calls} failed")
        return f"ok after {self.calls} attempts"


def make_retrying(service: Service):
    def fetch(state: State) -> dict: return {"result": service.call()}
    # --8<-- [start:retry]
    policy = RetryPolicy(max_attempts=3, initial_interval=0.01, jitter=False, retry_on=Flaky)
    g = StateGraph(State).add_node("fetch", fetch, retry_policy=policy)
    # --8<-- [end:retry]
    return g.add_edge(START, "fetch").add_edge("fetch", END).compile()


# --8<-- [start:fallback]
def make_with_fallback(service: Service):
    def fetch(state: State) -> dict:
        try:
            return {"result": service.call(), "error": ""}
        except Flaky as e:
            return {"error": str(e)}                      # turn the exception into DATA

    def route(state: State) -> Literal["fallback", "__end__"]:
        return "fallback" if state["error"] else END

    def fallback(state: State) -> dict:
        return {"result": "cached answer (service down)"}

    return (StateGraph(State).add_node("fetch", fetch).add_node("fallback", fallback)
            .add_edge(START, "fetch").add_conditional_edges("fetch", route).add_edge("fallback", END).compile())
# --8<-- [end:fallback]


def main() -> None:
    svc = Service(fail_times=2)
    print("retry   :", make_retrying(svc).invoke({"result": "", "error": ""})["result"])
    svc = Service(fail_times=5)
    try:
        make_retrying(svc).invoke({"result": "", "error": ""})
    except Flaky as e:
        print("retry   : gave up ->", e, f"({svc.calls} calls)")
    print("fallback:", make_with_fallback(Service(fail_times=9)).invoke({"result": "", "error": ""})["result"])


if __name__ == "__main__":
    main()
