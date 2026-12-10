"""Day 2 · Lab 8 (main lab) — The lab assistant, version 2: check the data, fit models in parallel, keep the best,
and take more data until the half-life is precise enough.   Offline & deterministic.  Run: python 08_decay_model_comparison.py

take_data -> quality gate -> fit x3 in parallel (Send) -> choose_model -> (precise enough? END : take_data)
"""
import operator, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import END, START, StateGraph
from langgraph.types import RetryPolicy, Send
from common import decay

MODELS = ["no background", "background subtracted", "constant"]
STEP = 20                 # bins added per round of measuring
TARGET = 0.03             # stop when sigma / half-life <= 3 %
MAX_ROUNDS = 3


class Run(TypedDict):
    all_times: list[float]          # the full run, as if the detector were still counting
    all_counts: list[int]
    background_cps: float
    interval_s: float
    times: list[float]              # what the assistant has looked at so far
    counts: list[int]
    rounds: int
    fits: Annotated[list[dict], operator.add]     # parallel workers append here: needs a reducer
    best: dict
    verdict: str


def take_data(run: Run) -> dict:
    n = (run["rounds"] + 1) * STEP
    return {"times": run["all_times"][:n], "counts": run["all_counts"][:n], "rounds": run["rounds"] + 1}


# --8<-- [start:gate]
def quality_gate(run: Run):
    if len(run["counts"]) < 10 or sum(run["counts"]) == 0:
        return "request_more_data"                                          # poor data: a different path
    bg = run["background_cps"] * run["interval_s"]
    return [Send("fit", {"model": m, "times": run["times"], "counts": run["counts"], "bg": bg, "round": run["rounds"]})
            for m in MODELS]                                                # good data: one worker per model
# --8<-- [end:gate]


class SolverHiccup(Exception):
    """A transient numerical failure (think: a solver that sometimes does not converge)."""

CALLS = {"background subtracted": 0}

# --8<-- [start:fit]
def fit(job: dict) -> dict:
    if job["model"] == "background subtracted":
        CALLS[job["model"]] += 1
        if CALLS[job["model"]] % 2:                                         # the first try of each round fails...
            raise SolverHiccup("did not converge")                          # ...so RetryPolicy has work to do
    if job["model"] == "no background":
        r = decay.fit_exponential(job["times"], job["counts"])
    elif job["model"] == "background subtracted":
        r = decay.fit_exponential(job["times"], job["counts"], background_counts=job["bg"])
    else:
        r = decay.fit_constant(job["times"], job["counts"])
    return {"fits": [dict(r, model=job["model"], round=job["round"])]}
# --8<-- [end:fit]


# --8<-- [start:choose]
def choose_model(run: Run) -> dict:
    current = [f for f in run["fits"] if f["round"] == run["rounds"]]      # the reducer kept every round's fits
    best = min(current, key=lambda f: f["chi2_red"])
    precision = best["sigma_s"] / best["half_life_s"] if best["sigma_s"] else 1.0
    return {"best": best, "verdict": f"precision {precision:.1%} after {len(run['counts'])} bins"}

def precise_enough(run: Run) -> str:
    b = run["best"]
    if b["sigma_s"] / b["half_life_s"] > TARGET and run["rounds"] < MAX_ROUNDS:
        return "take_data"                                                  # loop: measure for longer
    return END                                                              # stop: target met or rounds used up
# --8<-- [end:choose]


def request_more_data(run: Run) -> dict:
    return {"verdict": f"too few usable bins ({len(run['counts'])}); measure for longer"}


# --8<-- [start:graph]
graph = (StateGraph(Run)
         .add_node("take_data", take_data)
         .add_node("fit", fit, retry_policy=RetryPolicy(max_attempts=3, initial_interval=0.01, jitter=False, retry_on=SolverHiccup))
         .add_node("choose_model", choose_model)
         .add_node("request_more_data", request_more_data)
         .add_edge(START, "take_data")
         .add_conditional_edges("take_data", quality_gate, ["fit", "request_more_data"])
         .add_edge("fit", "choose_model")
         .add_conditional_edges("choose_model", precise_enough, ["take_data", END])
         .add_edge("request_more_data", END)
         .compile())
# --8<-- [end:graph]


def start(times, counts) -> dict:
    return {"all_times": times, "all_counts": counts, "background_cps": decay.RUN1_BACKGROUND_CPS, "interval_s": 10.0,
            "times": [], "counts": [], "rounds": 0, "fits": [], "best": {}, "verdict": ""}


def main() -> None:
    times, counts = decay.read_csv(decay.RUN1)
    out = graph.invoke(start(times, counts))
    for f in sorted(out["fits"], key=lambda f: (f["round"], MODELS.index(f["model"]))):   # parallel != ordered
        print(f"round {f['round']}  {f['model']:<22} T1/2 = {f['half_life_s']:>7} +/- {f['sigma_s']:<5} chi2_red = {f['chi2_red']}")
    b = out["best"]
    print(f"best: {b['model']}, {b['half_life_s']} +/- {b['sigma_s']} s ({out['verdict']})")
    name, ref = decay.nearest_isotope(b["half_life_s"])
    print(f"closest reference: {name} ({ref} s), {decay.pull(b['half_life_s'], b['sigma_s'], ref):.1f} sigma away")
    print("solver calls for 'background subtracted':", CALLS["background subtracted"], "(2 rounds x 1 failure + 1 success)")
    short = graph.invoke(start(times[:6], counts[:6]))
    print("only 6 bins ->", short["verdict"])


if __name__ == "__main__":
    main()
