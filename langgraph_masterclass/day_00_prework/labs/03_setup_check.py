"""Day 0 · Pre-work 3 — Setup check. Run: python 03_setup_check.py  — every line must say OK before Day 1."""
# NO_CAPTURE  (output depends on the machine; tests check it has no MISSING line)
import importlib, sys

def check(name: str) -> None:
    try:
        importlib.import_module(name); print(f"OK      {name}")
    except Exception as e:                       # show the reason, keep checking the rest
        print(f"MISSING {name}: {type(e).__name__}")

def main() -> None:
    print("OK      python 3.11+" if sys.version_info >= (3, 11) else "MISSING python 3.11+")
    for name in ("langgraph", "langchain_core", "numpy", "pydantic", "pytest"):
        check(name)

if __name__ == "__main__":
    main()
