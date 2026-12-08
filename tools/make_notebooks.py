"""Generate one Jupyter notebook per day from the tested lab scripts, then execute it (nbclient) to prove it runs.
usage: python tools/make_notebooks.py"""
import ast, pathlib, re, sys
import nbformat as nbf
from nbclient import NotebookClient
ROOT = pathlib.Path(__file__).resolve().parents[1] / "langgraph_masterclass"
PICK = {1: ["01_hello_graph", "02_state_schemas", "04_conversation_agent"], 2: ["01_conditional_routing", "02_reducers", "04_send_parallel", "07_research_workflow"],
        3: ["01_checkpointing", "02_threads_state_history", "05_interrupt_approval"], 4: ["01_tools", "02_tool_loop_by_hand", "07_research_team"],
        5: ["01_stream_modes", "02_token_streaming", "03_custom_events"], 6: ["01_tracing", "04_eval_dataset", "06_retry_and_validation"]}

def cell_source(path):
    src = path.read_text()
    src = re.sub(r'\nif __name__ == "__main__":\n.*', "\n", src, flags=re.S)
    return src.strip() + ("\n\nmain()" if "def main()" in src else "")

for day, labs in PICK.items():
    d = ROOT / f"day_0{day}"; nb = nbf.v4.new_notebook()
    nb.cells.append(nbf.v4.new_markdown_cell(f"# Day {day} — lab notebook\nRuns fully offline (no API key). Each section is a tested lab script from `labs/`. "
                                             f"Open it from `notebooks/` or `labs/` — the first cell finds the labs folder."))
    nb.cells.append(nbf.v4.new_code_cell("import pathlib, sys, warnings\nwarnings.filterwarnings('ignore')\nLABS = pathlib.Path.cwd() if pathlib.Path.cwd().name == 'labs' else pathlib.Path.cwd().parent / 'labs'\nsys.path.insert(0, str(LABS))"))
    for name in labs:
        p = d / "labs" / f"{name}.py"; doc = ast.get_docstring(ast.parse(p.read_text())) or name
        nb.cells.append(nbf.v4.new_markdown_cell(f"## {doc.splitlines()[0]}"))
        nb.cells.append(nbf.v4.new_code_cell(f"__file__ = str(LABS / '{name}.py')\n" + cell_source(p)))
    nbf.write(nb, d / "notebooks" / f"day_0{day}_labs.ipynb")
    NotebookClient(nb, timeout=120, resources={"metadata": {"path": str(d / "labs")}}).execute()
    nbf.write(nb, d / "notebooks" / f"day_0{day}_labs.ipynb")            # saved WITH outputs
    errs = [o for c in nb.cells if c.cell_type == "code" for o in c.get("outputs", []) if o.get("output_type") == "error"]
    print(f"day_0{day}: {len(nb.cells)} cells executed, errors={len(errs)}")
