"""Day 3 · Lab 8 (main lab) — The lab assistant, version 3: a lab notebook with sign-off.
Every run is a thread saved to SQLite; detector calibration lives in a Store; a human approves before results are
published to the group's shared table; any run can be replayed from its checkpoints.
Offline & deterministic.  Run: python 08_lab_notebook_signoff.py"""
import csv, sqlite3, sys, tempfile, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from typing_extensions import TypedDict
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.store.base import BaseStore
from langgraph.store.memory import InMemoryStore
from langgraph.types import Command, interrupt
from common import decay


class Run(TypedDict):
    path: str
    detector: str
    results_csv: str
    background_cps: float
    interval_s: float
    efficiency: float
    half_life_s: float
    sigma_s: float
    activity_bq: float
    decision: str
    comment: str
    status: str


# --8<-- [start:calibrate]
def calibrate(run: Run, *, store: BaseStore) -> dict:
    item = store.get(("detector", run["detector"]), "calibration")     # long-term memory, shared by every run
    return {"efficiency": item.value["efficiency"]}
# --8<-- [end:calibrate]

def fit(run: Run) -> dict:
    times, counts = decay.read_csv(run["path"])
    bg = run["background_cps"] * run["interval_s"]
    r = decay.fit_exponential(times, counts, background_counts=bg)
    net_rate = (counts[0] - bg) / run["interval_s"]                    # first bin: rate at t ~ 0
    return {"half_life_s": r["half_life_s"], "sigma_s": r["sigma_s"], "activity_bq": round(net_rate / run["efficiency"], 1)}

# --8<-- [start:signoff]
def sign_off(run: Run) -> dict:
    answer = interrupt({"question": "Publish this result to the group table?",       # PAUSE: saved, returns to caller
                        "half_life_s": run["half_life_s"], "sigma_s": run["sigma_s"], "activity_bq": run["activity_bq"]})
    return {"decision": answer["decision"], "comment": answer.get("comment", "")}  # nothing irreversible here

def after_sign_off(run: Run) -> str:
    return "publish" if run["decision"] == "approve" else END

def publish(run: Run) -> dict:                                                   # the side effect: AFTER approval,
    with open(run["results_csv"], "a", newline="") as f:                         # in its own node
        csv.writer(f).writerow([pathlib.Path(run["path"]).name, run["half_life_s"], run["sigma_s"], run["comment"]])
    return {"status": "published"}
# --8<-- [end:signoff]


def build(db_path, store):
    # --8<-- [start:build]
    saver = SqliteSaver(sqlite3.connect(db_path, check_same_thread=False))      # the lab notebook on disk
    return (StateGraph(Run)
            .add_node("calibrate", calibrate).add_node("fit", fit)
            .add_node("sign_off", sign_off).add_node("publish", publish)
            .add_edge(START, "calibrate").add_edge("calibrate", "fit").add_edge("fit", "sign_off")
            .add_conditional_edges("sign_off", after_sign_off, ["publish", END]).add_edge("publish", END)
            .compile(checkpointer=saver, store=store))
    # --8<-- [end:build]


def new_run(results_csv, path=decay.RUN1) -> dict:
    return {"path": str(path), "detector": "geiger-01", "results_csv": str(results_csv), "background_cps": decay.RUN1_BACKGROUND_CPS,
            "interval_s": 10.0, "efficiency": 0.0, "half_life_s": 0.0, "sigma_s": 0.0, "activity_bq": 0.0,
            "decision": "", "comment": "", "status": "measured"}


def setup():
    work = pathlib.Path(tempfile.mkdtemp())
    store = InMemoryStore()
    store.put(("detector", "geiger-01"), "calibration", {"efficiency": 0.25})     # measured once, used by every run
    return work, store, build(work / "notebook.db", store)


def main() -> None:
    work, store, graph = setup()
    results = work / "group_results.csv"
    run1 = {"configurable": {"thread_id": "run-2027-01-12-Ba137m"}}
    # --8<-- [start:drive]
    paused = graph.invoke(new_run(results), run1, version="v2")
    print("paused for sign-off:", paused.interrupts[0].value)
    done = graph.invoke(Command(resume={"decision": "approve", "comment": "checked by AA"}), run1, version="v2")
    # --8<-- [end:drive]
    print("run 1 status       :", done.value["status"])
    run2 = {"configurable": {"thread_id": "run-2027-01-13-Ba137m"}}
    graph.invoke(new_run(results), run2, version="v2")
    print("run 2 decision     :", graph.invoke(Command(resume={"decision": "reject"}), run2, version="v2").value["decision"])
    print("group table        :", results.read_text().strip())
    # --8<-- [start:replay]
    history = list(graph.get_state_history(run1))                                # newest first
    before_fit = next(s for s in history if s.next == ("fit",))
    replay = graph.invoke(None, before_fit.config, version="v2")                  # re-run from that checkpoint
    # --8<-- [end:replay]
    again = replay.interrupts[0].value
    print("checkpoints in run 1:", len(history))
    print("replayed fit equals original:", again["half_life_s"] == done.value["half_life_s"])
    print("table unchanged by replay   :", results.read_text().count("\n") == 1)


if __name__ == "__main__":
    main()
