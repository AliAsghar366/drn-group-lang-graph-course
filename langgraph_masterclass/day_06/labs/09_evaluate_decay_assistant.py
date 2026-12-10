"""Day 6 · Lab 9 (main lab) — The lab assistant, version 6: evaluate it on cases with KNOWN answers and gate changes.
Synthetic data -> assistant -> scientific evaluators -> score -> regression gate against a stored baseline.
Then a 'small refactor' breaks the background subtraction, and the gate catches it.
Offline & deterministic.  Run: python 09_evaluate_decay_assistant.py"""
import json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from typing import Literal
from typing_extensions import TypedDict
from pydantic import BaseModel, Field, ValidationError
from langgraph.graph import END, START, StateGraph
from common import decay

BASELINE = pathlib.Path(__file__).with_name("decay_baseline.json")


# --8<-- [start:schema]
class Result(BaseModel):
    """What the assistant must hand back: a value, its uncertainty and a unit. Anything else is rejected."""
    half_life: float = Field(gt=0)
    sigma: float = Field(gt=0)
    unit: Literal["s"]
# --8<-- [end:schema]


class Case(TypedDict):
    times: list[float]
    counts: list[int]
    background_cps: float
    interval_s: float
    result: dict
    route: str


def build(background_bug: bool = False):
    def gate(c: Case) -> str:
        return "fit" if len(c["counts"]) >= 10 else "request_more_data"

    def fit(c: Case) -> dict:
        bg = c["background_cps"] if background_bug else c["background_cps"] * c["interval_s"]   # BUG: per second, not per bin
        r = decay.fit_exponential(c["times"], c["counts"], background_counts=bg)
        out = Result(half_life=r["half_life_s"], sigma=r["sigma_s"], unit="s")                 # validated on the way out
        return {"result": out.model_dump(), "route": "fit"}

    def request_more_data(c: Case) -> dict:
        return {"result": {}, "route": "request_more_data"}

    return (StateGraph(Case).add_node("fit", fit).add_node("request_more_data", request_more_data)
            .add_conditional_edges(START, gate, ["fit", "request_more_data"])
            .add_edge("fit", END).add_edge("request_more_data", END).compile())


# --8<-- [start:dataset]
def dataset() -> list[dict]:
    """15 cases with known answers: 12 good runs across half-lives and source strengths, 3 too short to fit."""
    cases = []
    for i, (t_half, strength) in enumerate([(t, s) for t in (24.6, 153.1, 600.0, 3257.0) for s in (20, 40, 80)]):
        interval = t_half / 15
        t, c = decay.simulate_counts(t_half, rate0_cps=strength, background_cps=5.0, interval_s=interval, n_points=60, seed=100 + i)
        cases.append(dict(inputs=dict(times=t, counts=c, background_cps=5.0, interval_s=interval), expected=dict(half_life=t_half, route="fit")))
    for i in range(3):
        t, c = decay.simulate_counts(153.1, n_points=6, seed=200 + i)
        cases.append(dict(inputs=dict(times=t, counts=c, background_cps=0.5, interval_s=10.0), expected=dict(route="request_more_data")))
    return cases
# --8<-- [end:dataset]


# --8<-- [start:evaluators]
def within_3_sigma(out, exp):
    if exp["route"] != "fit": return True
    r = out["result"]
    return decay.pull(r["half_life"], r["sigma"], exp["half_life"]) < 3

def has_unit(out, exp):        return exp["route"] != "fit" or out["result"].get("unit") == "s"
def has_uncertainty(out, exp): return exp["route"] != "fit" or out["result"].get("sigma", 0) > 0
def right_route(out, exp):     return out["route"] == exp["route"]
EVALUATORS = [within_3_sigma, has_unit, has_uncertainty, right_route]
# --8<-- [end:evaluators]


def evaluate(graph) -> dict:
    rows = []
    for case in dataset():
        out = graph.invoke({**case["inputs"], "result": {}, "route": ""})
        rows.append({e.__name__: e(out, case["expected"]) for e in EVALUATORS})
    per = {e.__name__: sum(r[e.__name__] for r in rows) / len(rows) for e in EVALUATORS}
    return {"per_evaluator": per, "score": round(sum(per.values()) / len(per), 3)}


# --8<-- [start:gate]
def regression_gate(score: float, tolerance: float = 0.02) -> bool:
    baseline = json.loads(BASELINE.read_text())["score"]
    return score >= baseline - tolerance                    # fail the change if quality drops
# --8<-- [end:gate]


def main() -> None:
    good = evaluate(build())
    print("evaluators :", {k: f"{v:.0%}" for k, v in good["per_evaluator"].items()})
    print("score      :", good["score"], "| gate passes:", regression_gate(good["score"]))
    bad = evaluate(build(background_bug=True))
    print("after the 'refactor' (background per second, not per bin):")
    print("evaluators :", {k: f"{v:.0%}" for k, v in bad["per_evaluator"].items()})
    print("score      :", bad["score"], "| gate passes:", regression_gate(bad["score"]))
    try:
        Result(half_life=157.6, sigma=2.7, unit="min")
    except ValidationError as e:
        print("schema rejects a result in minutes:", e.errors()[0]["type"])


if __name__ == "__main__":
    main()
