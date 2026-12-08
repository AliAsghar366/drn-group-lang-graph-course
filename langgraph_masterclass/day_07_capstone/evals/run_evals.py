"""Capstone evaluation: run every dataset question, compute metrics, apply the regression gate.
Run: python evals/run_evals.py        (exit code 1 if the gate blocks)"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT), str(ROOT.parent)]
from research_system.runner import make_app, run

THRESHOLDS = {"evidence_items": 3, "citation_coverage": 1.0, "grounded_ratio": 0.8, "distinct_sources_cited": 2}
HEADINGS = ["## 1. Retrieved evidence", "## 2. Model-generated analysis", "## 3. Quality assurance", "## 4. Excluded sources"]

def metrics(state: dict) -> dict:
    claims = state["verified"] or []
    cited = {s for c in claims if c["grounded"] for s in c["sources"]}
    return {
        "evidence_items": len([e for e in state["evidence"] if not e["suspicious"]]),
        "citation_coverage": round(sum(c["valid_ids"] for c in claims) / len(claims), 2) if claims else 0.0,
        "grounded_ratio": round(sum(c["grounded"] for c in claims) / len(claims), 2) if claims else 0.0,
        "distinct_sources_cited": len(cited),
        "structure_ok": all(h in state["report"] for h in HEADINGS),
        "qa_approved": state["qa"] == "APPROVE",
    }

def passed(m: dict) -> bool:
    return all(m[k] >= v for k, v in THRESHOLDS.items()) and m["structure_ok"] and m["qa_approved"]

def evaluate(dataset, **kw):
    rows = []
    for item in dataset:
        state = run(make_app(**kw), item["question"], thread_id=item["id"])
        m = metrics(state); rows.append({"id": item["id"], **m, "pass": passed(m)})
    return {"rows": rows, "score": sum(r["pass"] for r in rows) / len(rows)}

def gate(score: float, baseline_path=ROOT / "evals/baseline.json") -> dict:
    base = json.loads(pathlib.Path(baseline_path).read_text())["score"]
    return {"baseline": base, "candidate": score, "passed": score >= base}

def main() -> int:
    report = evaluate(json.loads((ROOT / "evals/dataset.json").read_text()))
    for r in report["rows"]:
        print(f"{r['id']}  {'PASS' if r['pass'] else 'FAIL'}  evidence={r['evidence_items']} coverage={r['citation_coverage']} grounded={r['grounded_ratio']} sources={r['distinct_sources_cited']} qa={'ok' if r['qa_approved'] else 'no'}")
    g = gate(report["score"])
    print(f"score {report['score']:.2f} vs baseline {g['baseline']:.2f} -> {'PASS' if g['passed'] else 'BLOCK MERGE'}")
    return 0 if g["passed"] else 1

if __name__ == "__main__":
    sys.exit(main())
