# Setup & Installation Guide

Everything in the course runs **offline** on a laptop: no API key, no account, no GPU.

## 1. What you need
| Item | Version | Check |
|---|---|---|
| Python | 3.11 or newer (built and tested on 3.13) | `python --version` |
| pip | recent | `pip --version` |
| Git | any | `git --version` |
| Editor | VS Code, PyCharm or similar | — |
| Disk / RAM | ~1 GB / 4 GB | — |

## 2. Get the code
```bash
git clone <repository-url> langgraph-masterclass
cd langgraph-masterclass
```

## 3. Create a virtual environment and install
**macOS / Linux**
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
**Windows (PowerShell)**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
If PowerShell blocks the activate script: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

## 4. Verify the install (≈ 1 minute)
```bash
cd langgraph_masterclass
pytest -q                 # all days' tested labs (Day 6 student suites fail on purpose and are excluded)
python day_01/labs/01_hello_graph.py
```
You should see `final state: {'text': 'HELLO LANGGRAPH!', 'log': ['clean', 'shout']}` followed by the stream updates.

## 5. Daily workflow
```bash
cd langgraph_masterclass/day_0N
python labs/<file>.py          # run a lab (Day 7: see its README)
pytest . -q                    # check the day
jupyter lab notebooks/         # optional: notebooks (needs `pip install jupyterlab`)
```

## 6. Environment variables
Copy `.env.example` to `.env` (do not commit it). Defaults need nothing. Variables are read from your shell environment; export them or use a tool such as `python-dotenv` (not required).

## 7. Optional: a real LLM (live mode)
The labs use a scripted offline model so results are repeatable. To try a real model:
```bash
export LLM_MODE=live
export LLM_MODEL=<model id from your provider>
export <PROVIDER>_API_KEY=...        # the variable name your provider documents
pip install <the langchain integration package for your provider>
```
Graph code does not change. **Live mode is not covered by the course's automated tests**, and outputs will differ from `expected_output/`.

## 8. Optional: LangSmith tracing
```bash
export LANGSMITH_TRACING=true
export LANGSMITH_API_KEY=...
```
Day 6 teaches a local trace collector that needs no account. The cloud upload path is illustrative and was not exercised in the offline build.

## 9. Troubleshooting
| Symptom | Fix |
|---|---|
| `ModuleNotFoundError: langgraph` | Activate the venv; re-run `pip install -r requirements.txt`. |
| `ModuleNotFoundError: common` | Run labs from inside the day folder (or the repo's `langgraph_masterclass/`). |
| `python: command not found` | Try `python3`; on Windows use `py -3`. |
| Python < 3.11 | Install a newer Python (pyenv, python.org, or your package manager). |
| Old behaviour / wrong API | `pip list | grep -i lang` and compare with `requirements.txt` — LangGraph 1.x APIs differ from 0.x tutorials. |
| Port in use (Day 5 server) | Choose another port: `uvicorn app:app --port 8001`. |
| SQLite "database is locked" | Close other processes using the same `.sqlite` file. |
| Corporate proxy blocks pip | Set `PIP_INDEX_URL` / `HTTPS_PROXY` per your IT policy. |

## 10. Rebuilding the slides and handbooks (instructors only)
See `requirements-build.txt` and `tools/course/`. Needs LibreOffice, Poppler, Node + Playwright Chromium in addition to pip packages.
