"""Day 0 · Pre-work 1 — The Python you need on Day 1: functions, dicts, type hints, TypedDict.  Run: python 01_python_refresher.py

Read each block, predict what it prints, then run the file. Change one thing per block and run again.
"""
from typing_extensions import TypedDict


# 1. A function that takes a dict and returns a NEW dict with one key changed.
#    LangGraph nodes look exactly like this.
def add_one_to_count(record: dict) -> dict:
    return {"count": record["count"] + 1}


# 2. A TypedDict names the keys and their types. It is only a hint: Python does not check it at run time.
class Measurement(TypedDict):
    isotope: str
    counts: list[int]


# 3. List comprehensions and zip: the two tools used most in the labs.
def net_counts(counts: list[int], background: int) -> list[int]:
    return [c - background for c in counts]


def main() -> None:
    record = {"count": 1, "unit": "s"}
    update = add_one_to_count(record)
    print("update          :", update)
    print("merged          :", {**record, **update})            # how a partial update is merged into a dict
    m: Measurement = {"isotope": "Ba-137m", "counts": [406, 424, 393]}
    print("measurement     :", m["isotope"], m["counts"])
    print("net counts      :", net_counts(m["counts"], 30))
    print("time and counts :", list(zip([0, 10, 20], m["counts"])))


if __name__ == "__main__":
    main()
