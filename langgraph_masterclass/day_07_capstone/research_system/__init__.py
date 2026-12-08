import pathlib, sys
_p = str(pathlib.Path(__file__).resolve().parents[2])      # langgraph_masterclass/ (holds `common`)
if _p not in sys.path: sys.path.append(_p)
