"""Solution — Exercise 2: warn at sign-off when a result drifts from the last approved one (Store, across runs)."""
import importlib.util, math, pathlib, sqlite3
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.store.base import BaseStore
from langgraph.types import interrupt

_p = pathlib.Path(__file__).resolve().parents[2] / "labs" / "08_lab_notebook_signoff.py"
_spec = importlib.util.spec_from_file_location("notebook", _p); lab = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(lab)
NS = ("results", "Ba-137m")

def disagrees(new, s_new, old, s_old) -> bool:
    return abs(new - old) > 3 * math.sqrt(s_new ** 2 + s_old ** 2)

def sign_off(run, *, store: BaseStore) -> dict:
    last = store.get(NS, "last")
    payload = {"half_life_s": run["half_life_s"], "sigma_s": run["sigma_s"], "previous": None, "warning": False}
    if last:
        payload["previous"] = last.value["half_life_s"]
        payload["warning"] = disagrees(run["half_life_s"], run["sigma_s"], last.value["half_life_s"], last.value["sigma_s"])
    answer = interrupt(payload)
    return {"decision": answer["decision"], "comment": answer.get("comment", "")}

def publish(run, *, store: BaseStore) -> dict:
    store.put(NS, "last", {"half_life_s": run["half_life_s"], "sigma_s": run["sigma_s"]})
    return lab.publish(run)

def build(db_path, store):
    saver = SqliteSaver(sqlite3.connect(db_path, check_same_thread=False))
    return (StateGraph(lab.Run)
            .add_node("calibrate", lab.calibrate).add_node("fit", lab.fit).add_node("sign_off", sign_off).add_node("publish", publish)
            .add_edge(START, "calibrate").add_edge("calibrate", "fit").add_edge("fit", "sign_off")
            .add_conditional_edges("sign_off", lab.after_sign_off, ["publish", END]).add_edge("publish", END)
            .compile(checkpointer=saver, store=store))
