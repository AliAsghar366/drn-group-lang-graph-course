"""Record REAL responses for the eval questions so tests are deterministic.  Run: python record_fixtures.py  (needs network)"""
import json, pathlib, time
from research_system import retrieval
from research_system.agents import plan_queries

QUESTIONS = json.loads((pathlib.Path(__file__).parent / "evals" / "dataset.json").read_text())
for q in QUESTIONS:
    for source in retrieval.SOURCES:
        for query in plan_queries(q["question"]):
            if (retrieval.FIXTURES / retrieval._key(source, query)).exists(): continue      # keep what we already have
            time.sleep(2)                                                                    # be polite to the APIs
            try: print(f"{source:9} {query!r:60} -> {retrieval.record(source, query)} items")
            except Exception as e: print(f"{source:9} {query!r:60} -> FAILED {type(e).__name__}: {str(e)[:60]}")
