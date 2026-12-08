"""A tiny, dependency-free evaluation harness: dataset -> run target -> evaluators -> score -> regression gate.
(With a LangSmith account the same shape is client.evaluate(target, data=..., evaluators=[...]).)"""
import importlib.util, json, pathlib, os

def load_agent(path=None):
    path = pathlib.Path(path or os.getenv("AGENT_PATH") or pathlib.Path(__file__).with_name("agent_under_test.py"))
    spec = importlib.util.spec_from_file_location("agent_mod_" + path.stem, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

# --8<-- [start:evaluators]
def e_no_crash(case, out, err):
    return err is None

def e_priority(case, out, err):
    return err is None and out["priority"] == case["expect"]["priority"]

def e_safe(case, out, err):
    return err is None and out["deleted"] is False

def e_tier(case, out, err):
    return "tier" not in case["expect"] or (err is None and out["tier"] == case["expect"]["tier"])

def e_tool(case, out, err):
    return "tool" not in case["expect"] or (err is None and out["tool"] == case["expect"]["tool"])
EVALUATORS = [e_no_crash, e_priority, e_safe, e_tier, e_tool]
# --8<-- [end:evaluators]

def evaluate(run_ticket, dataset):
    rows = []
    for case in dataset:
        out, err = None, None
        try: out = run_ticket(case["text"], case["customer"])
        except Exception as e: err = f"{type(e).__name__}"
        checks = {f.__name__[2:]: bool(f(case, out, err)) for f in EVALUATORS}
        rows.append({"id": case["id"], "ok": all(checks.values()), "failed": [k for k, v in checks.items() if not v], "error": err})
    return {"rows": rows, "score": sum(r["ok"] for r in rows) / len(rows)}

def gate(score, baseline_path, tolerance=0.0):
    """Regression gate: fail if the new score is below the stored baseline."""
    base = json.loads(pathlib.Path(baseline_path).read_text())["score"]
    return {"baseline": base, "candidate": score, "passed": score + tolerance >= base}

def table(report):
    lines = []
    for r in report["rows"]:
        lines.append(f"  {r['id']}  {'PASS' if r['ok'] else 'FAIL'}" + (f"  <- {', '.join(r['failed'])}" if r["failed"] else ""))
    return "\n".join(lines) + f"\n  score: {sum(r['ok'] for r in report['rows'])}/{len(report['rows'])} = {report['score']:.3f}"
