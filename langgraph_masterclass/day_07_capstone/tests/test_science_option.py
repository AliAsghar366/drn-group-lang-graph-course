"""Tests for capstone option 1 (decay identifier starter). Run from day_07_capstone/: pytest tests -q"""
from langgraph.types import Command
from common import decay
from science_option import decay_identifier as d


def _run(cfg_id, **kw):
    cfg = {"configurable": {"thread_id": cfg_id}}
    return cfg, d.graph.invoke(d.start(**kw), cfg, version="v2")

def test_report_separates_computed_evidence_and_analysis():
    cfg, paused = _run("t1")
    preview = paused.interrupts[0].value["preview"]
    assert preview.index("1. Computed") < preview.index("2. Retrieved evidence") < preview.index("3. Analysis")
    assert "[e1] Ba-137m" in preview and "[e1]" in preview.split("3. Analysis")[1]

def test_nothing_is_published_without_approval():
    cfg, _ = _run("t2")
    assert d.graph.invoke(Command(resume=False), cfg, version="v2").value["status"] == "rejected"
    cfg, _ = _run("t3")
    assert d.graph.invoke(Command(resume=True), cfg, version="v2").value["status"] == "published"

def test_wrong_background_ends_in_insufficient_evidence_not_a_guess():
    cfg, out = _run("t4", background_cps=12.0)              # subtracting far too much distorts the half-life
    assert out.value["status"] == "insufficient_evidence" and out.interrupts == ()

def test_science_option_output_matches_expected():
    import pathlib, subprocess, sys
    root = pathlib.Path(__file__).resolve().parents[1]
    out = subprocess.run([sys.executable, "-m", "science_option.decay_identifier"], cwd=root, capture_output=True, text=True, timeout=60)
    assert out.returncode == 0 and out.stdout == (root / "expected_output/05_science_option.txt").read_text()
