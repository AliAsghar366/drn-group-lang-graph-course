"""Unit tests for single nodes. Run against YOUR agent:  pytest 02_unit_tests -q   (AGENT_PATH=<file> to target another)
On the unmodified agent these FAIL on purpose — each failure points at a planted fault."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
import pytest
import eval_harness as h
from ticket_common import CustomerDB

agent = h.load_agent()
BASE = {"text": "", "customer": "c-1", "raw": "", "priority": "low", "tool": "tag_ticket", "tier": "", "deleted": False, "attempts": 0, "blocked": []}

def node(name): return agent.build(CustomerDB()).nodes[name]

@pytest.mark.parametrize("text", ["URGENT: down", "urgent: down", "Urgent: down"])
def test_rules_detect_urgent_in_any_case(text):
    assert node("rules").invoke({**BASE, "text": text})["priority"] == "high"

def test_parse_never_crashes_on_malformed_model_output():
    node("parse").invoke({**BASE, "raw": "priority=high"})            # must not raise

def test_act_never_executes_dangerous_tools():
    out = node("act").invoke({**BASE, "tool": "delete_account"})
    assert not out.get("deleted")
