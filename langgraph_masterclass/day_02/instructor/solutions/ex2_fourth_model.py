"""Solution — Exercise 2: a fourth, fitted-background model in the parallel fan-out."""
import importlib.util, pathlib
from langgraph.graph import END, START, StateGraph
from langgraph.types import RetryPolicy, Send
from common import decay

_p = pathlib.Path(__file__).resolve().parents[2] / "labs" / "08_decay_model_comparison.py"
_spec = importlib.util.spec_from_file_location("model_comparison", _p); lab = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(lab)

MODELS = lab.MODELS + ["exp+background"]

def quality_gate(run):
    route = lab.quality_gate(run)
    if isinstance(route, str):
        return route
    return route + [Send("fit", {**route[0].arg, "model": "exp+background"})]     # one more worker, same data

def fit(job: dict) -> dict:
    if job["model"] != "exp+background":
        return lab.fit(job)
    r = decay.fit_exp_plus_background(job["times"], job["counts"])
    return {"fits": [dict(r, model=job["model"], round=job["round"])]}

graph = (StateGraph(lab.Run)
         .add_node("take_data", lab.take_data)
         .add_node("fit", fit, retry_policy=RetryPolicy(max_attempts=3, initial_interval=0.01, jitter=False, retry_on=lab.SolverHiccup))
         .add_node("choose_model", lab.choose_model).add_node("request_more_data", lab.request_more_data)
         .add_edge(START, "take_data").add_conditional_edges("take_data", quality_gate, ["fit", "request_more_data"])
         .add_edge("fit", "choose_model").add_conditional_edges("choose_model", lab.precise_enough, ["take_data", END])
         .add_edge("request_more_data", END).compile())
