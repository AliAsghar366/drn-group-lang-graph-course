"""Solution — Exercise 2: an outlier filter node for the decay pipeline."""
import importlib.util, math, pathlib
from langgraph.graph import END, START, StateGraph

_p = pathlib.Path(__file__).resolve().parents[2] / "labs" / "05_decay_pipeline.py"
_spec = importlib.util.spec_from_file_location("decay_pipeline", _p); lab = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(lab)

class Run(lab.Run):
    dropped: list[float]

def outlier_filter(run: Run) -> dict:
    times, counts = run["times"], run["counts"]
    kept_t, kept_c, dropped = [], [], []
    for i, (t, c) in enumerate(zip(times, counts)):
        neighbours = sorted(counts[j] for j in range(i - 2, i + 3) if j != i and 0 <= j < len(counts))
        typical = neighbours[len(neighbours) // 2]             # median: one spike cannot drag it
        if abs(c - typical) > 5 * math.sqrt(max(typical, 1.0)):
            dropped.append(t)
        else:
            kept_t.append(t); kept_c.append(c)
    return {"times": kept_t, "counts": kept_c, "dropped": dropped}

graph = (StateGraph(Run)
         .add_node("load", lab.load).add_node("outlier_filter", outlier_filter)
         .add_node("subtract_background", lab.subtract_background).add_node("summarise", lab.summarise).add_node("report", lab.report)
         .add_edge(START, "load").add_edge("load", "outlier_filter").add_edge("outlier_filter", "subtract_background")
         .add_edge("subtract_background", "summarise").add_edge("summarise", "report").add_edge("report", END)
         .compile())
