"""Run every lab script and (re)write expected_output/<stem>.txt from the REAL stdout.
usage: python tools/capture_outputs.py [day_01 ...]   (labs containing '# NO_CAPTURE' are skipped)"""
import pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parents[1] / "langgraph_masterclass"
days = sys.argv[1:] or sorted(p.name for p in ROOT.glob("day_0*"))
for d in days:
    for s in sorted((ROOT / d / "labs").glob("0*.py")):
        if "# NO_CAPTURE" in s.read_text(): continue
        r = subprocess.run([sys.executable, s.name], cwd=s.parent, capture_output=True, text=True, timeout=180)
        if r.returncode: print("FAILED", s, r.stderr[-800:]); sys.exit(1)
        out = ROOT / d / "expected_output"; out.mkdir(exist_ok=True)
        (out / f"{s.stem}.txt").write_text(r.stdout); print("captured", d, s.stem)
