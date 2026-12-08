"""Generate every SVG for the given days (content/dayNN.py: ASSETS() function), then render to PNG. Usage: python tools/course/gen_assets.py 1 2 ..."""
import sys, pathlib, importlib, subprocess, os
R = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / "tools/design"), str(R)]
for n in map(int, sys.argv[1:]):
    m = importlib.import_module(f"content.day{n:02d}"); m.ASSETS()
env = dict(os.environ, NODE_PATH=subprocess.check_output(["npm", "root", "-g"], text=True).strip())
subprocess.run(["node", str(R / "tools/render_svgs.js"), str(R / "assets/src"), str(R / "assets/png")], check=True, env=env)
