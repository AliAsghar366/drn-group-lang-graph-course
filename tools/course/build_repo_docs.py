"""Generate per-day README.md + requirements.txt from content/meta/dayNN.py."""
import sys, pathlib, importlib
R = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R))
BASE = ["langgraph==1.2.25", "langchain==1.5.2", "langchain-core==1.9.2", "pydantic==2.14.4", "numpy==2.5.5", "pytest==9.2.0", "pytest-asyncio==1.5.0"]
EXTRA = {3: ["langgraph-checkpoint-sqlite==3.1.3"], 4: [], 5: ["langgraph-checkpoint-sqlite==3.1.3", "aiosqlite==0.22.1", "fastapi==0.165.2", "httpx==0.29.0", "uvicorn==0.54.0"],
         6: ["langsmith==0.16.10"], 7: ["langgraph-checkpoint-sqlite==3.1.3", "aiosqlite==0.22.1", "fastapi==0.165.2", "httpx==0.29.0", "uvicorn==0.54.0", "langsmith==0.16.10"]}
def item(x, prefix=""):
    name, _, note = x.partition(" (")
    return f"- `{prefix}{name.strip()}`" + (f" ({note}" if note else "")
DIRS = {i: f"day_0{i}" for i in range(1, 7)}; DIRS[7] = "day_07_capstone"
for d in range(1, 8):
    m = importlib.import_module(f"content.meta.day{d:02d}").M; dd = R / "langgraph_masterclass" / DIRS[d]
    (dd / "requirements.txt").write_text("# Day %d needs only these (the root requirements.txt covers every day).\n" % d + "\n".join(BASE + EXTRA.get(d, [])) + "\n")
    sub = "labs/" if d < 7 else ""
    L = [f"# Day {d} — {m['title']}", "", f"**Prerequisites:** {m['prereq']}", "", "## Objectives", *[f"- {o}" for o in m["objectives"]], "", "## Run it",
         "```bash", "cd langgraph_masterclass", "python -m venv .venv && source .venv/bin/activate     # Windows: .venv\\Scripts\\activate", "pip install -r requirements.txt", f"pytest {DIRS[d]} -q                 # the tested labs", "```", ""]
    if d < 7:
        L += ["Run a lab: `python labs/<file>.py` (from inside the day folder). Expected output for every lab is in `expected_output/`.", ""]
        if "main_lab" in m:      # teaching plan v2: one main lab, the rest are demos or optional
            L += ["## Main lab (75 minutes, in pairs)", f"- `{m['main_lab']}` — the decay lab assistant, version {d}", "",
                  "## Short labs the instructor demos in the teaching blocks", *[item(x) for x in m["demos"]], ""]
            if m["optional"]: L += ["## Optional (homework or the optional track, see docs/OPTIONAL_TRACK.md)", *[item(x) for x in m["optional"]], ""]
            if m["exercises"]: L += ["## Exercises", *[item(x, "exercises/") for x in m["exercises"]], ""]
            L += ["## Time plan (180 minutes)", *[f"- {a}: {b} min" for a, b in m["minutes"]], ""]
        else:
            L += ["## Labs", *[f"- `{x}`" for x in m["labs"]], ""]
        L += [
              "## For students", "- `exercises/` — starter files with `TODO`s (and tests that tell you when you're done).", "- `notebooks/` — the same labs as runnable notebooks.", "", "## For instructors", "- `instructor/solutions/` — reference solutions. Don't hand out before the lab.", ""]
        if d == 5: L += ["## Serve the API", "```bash", "cd day_05/labs/05_fastapi_app", "uvicorn app:app --port 8000        # then: curl localhost:8000/health", "# optional: API_KEY=secret uvicorn app:app   (requests then need header X-API-Key: secret)", "```", ""]
    else:
        L += ["```bash", "cd langgraph_masterclass/day_07_capstone", 'python -m research_system.cli "What is retrieval-augmented generation?"      # approves automatically', 'python -m research_system.cli "What is prompt injection in language models?" --reject', "python evals/run_evals.py                                                      # eval + regression gate", "pytest tests -q", "```", "",
              "Questions without recorded fixtures stop with `insufficient_evidence` (by design). Set `RESEARCH_SOURCES_MODE=live` to query the real Wikipedia, arXiv and Crossref APIs (needs network; not part of the automated tests).", "",
              "See `ARCHITECTURE.md`, `DEMO_GUIDE.md` and `TESTING.md`.", "",
              "## Capstone options", "1. **Decay identifier** (starter: `science_option/decay_identifier.py`, run `python -m science_option.decay_identifier`): fit a counts file, identify the isotope from reference evidence, get human approval.",
              "2. **Literature plus calculation:** add a calculation tool (for example `common.decay.particle_in_box_energy_ev`) to the reference system so the report has a computed section next to retrieved evidence and analysis.",
              "3. **Extend the reference system:** a new source or a new evaluator, as in `content/docs_capstone_assessment.md`.", "",
              "Option 1 cites a local reference table. For a literature source, record arXiv or Crossref fixtures for your isotopes first (`record_fixtures.py`, needs network): the shipped fixtures cover three AI questions only.", ""]
    L += ["## Troubleshooting", *[f"- **{a}** — {b}" for a, b in m["troubleshooting"]], "", "## Assignment", m["assignment"], ""]
    (dd / "README.md").write_text("\n".join(L))
print("per-day READMEs and requirements written")
