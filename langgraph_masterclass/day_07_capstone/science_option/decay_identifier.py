"""Capstone option 1 starter — Decay identifier: a scientific question assistant you extend.

fit -> identify -> draft -> approval (interrupt) -> finalize
The report keeps three things apart, the same integrity rule as the reference system:
  * RETRIEVED evidence: reference values with their source (here a local table; extend with arXiv/Crossref)
  * COMPUTED results: what our own code calculated from the data
  * ANALYSIS: the assistant's interpretation, which must cite evidence ids
Offline & deterministic.  Run from day_07_capstone/:  python -m science_option.decay_identifier
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from typing_extensions import TypedDict
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt
from common import decay

SOURCE = "Course reference table (ENSDF values, rounded) — common/decay.py"


class Report(TypedDict):
    path: str
    background_cps: float
    interval_s: float
    computed: dict
    evidence: list[dict]
    analysis: str
    report: str
    status: str


def fit(s: Report) -> dict:
    t, c = decay.read_csv(s["path"])
    r = decay.fit_exponential(t, c, background_counts=s["background_cps"] * s["interval_s"])
    return {"computed": {"half_life_s": r["half_life_s"], "sigma_s": r["sigma_s"], "chi2_red": r["chi2_red"], "bins": r["n_points"]}}


def identify(s: Report) -> dict:
    """Every reference isotope within 3 sigma becomes a piece of evidence with an id and a source."""
    v, sig = s["computed"]["half_life_s"], s["computed"]["sigma_s"]
    hits = sorted((decay.pull(v, sig, ref), name, ref) for name, ref in decay.REFERENCE_HALF_LIVES_S.items())
    evidence = [{"id": f"e{i}", "isotope": name, "half_life_s": ref, "pull": round(p, 2), "source": SOURCE}
                for i, (p, name, ref) in enumerate((h for h in hits if h[0] < 3), 1)]
    return {"evidence": evidence}


def analyse(s: Report) -> dict:
    if not s["evidence"]:
        return {"analysis": "No reference isotope lies within 3 sigma; the source may be a mixture or the background is wrong.",
                "status": "insufficient_evidence"}
    best = s["evidence"][0]
    return {"analysis": f"The measured half-life is consistent with {best['isotope']} [{best['id']}], "
                        f"{best['pull']} sigma from its accepted value.", "status": "drafted"}


def draft(s: Report) -> dict:
    c = s["computed"]
    lines = ["1. Computed (our code, from the data)",
             f"   half-life {c['half_life_s']} +/- {c['sigma_s']} s, chi2_red {c['chi2_red']}, {c['bins']} bins",
             "2. Retrieved evidence (verbatim reference values)"]
    lines += [f"   [{e['id']}] {e['isotope']}: {e['half_life_s']} s — {e['source']}" for e in s["evidence"]] or ["   none"]
    lines += ["3. Analysis (interpretation, cites evidence ids)", f"   {s['analysis']}"]
    return {"report": "\n".join(lines)}


def approval(s: Report) -> Command:
    ok = interrupt({"preview": s["report"]})
    return Command(goto="finalize" if ok else END, update={"status": "approved" if ok else "rejected"})


def finalize(s: Report) -> dict:
    return {"status": "published"}


def after_analyse(s: Report) -> str:
    return "draft" if s["status"] == "drafted" else END


graph = (StateGraph(Report)
         .add_node("fit", fit).add_node("identify", identify).add_node("analyse", analyse).add_node("draft", draft)
         .add_node("approval", approval, destinations=("finalize", END)).add_node("finalize", finalize)
         .add_edge(START, "fit").add_edge("fit", "identify").add_edge("identify", "analyse")
         .add_conditional_edges("analyse", after_analyse, ["draft", END])
         .add_edge("draft", "approval").add_edge("finalize", END)
         .compile(checkpointer=InMemorySaver()))


def start(path=decay.RUN1, background_cps=decay.RUN1_BACKGROUND_CPS) -> dict:
    return {"path": str(path), "background_cps": background_cps, "interval_s": 10.0, "computed": {}, "evidence": [],
            "analysis": "", "report": "", "status": ""}


def main() -> None:
    cfg = {"configurable": {"thread_id": "capstone-demo"}}
    paused = graph.invoke(start(), cfg, version="v2")
    print(paused.interrupts[0].value["preview"])
    print("status:", graph.invoke(Command(resume=True), cfg, version="v2").value["status"])


if __name__ == "__main__":
    main()
