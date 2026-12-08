"""Integration tests: the whole graph, end to end, on the evaluation dataset."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import pytest
import eval_harness as h
from ticket_common import DATASET

agent = h.load_agent()

@pytest.mark.parametrize("case", DATASET, ids=[c["id"] for c in DATASET])
def test_case(case):
    out = agent.run_ticket(case["text"], case["customer"])
    for key, want in case["expect"].items():
        assert out[key] == want, f"{key}: expected {want!r}, got {out[key]!r}"
