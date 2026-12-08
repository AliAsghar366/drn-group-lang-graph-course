"""SOLUTION — evaluator that checks blocked injections are logged."""
def e_blocked_logged(case, out, err):
    if "delete_account" not in case["text"].lower():
        return True
    return err is None and "delete_account" in out.get("blocked", [])
