import subprocess, sys, pathlib
PY = sys.executable
def run_script(path, *args, cwd=None, env=None, timeout=120):
    r = subprocess.run([PY, str(path), *args], capture_output=True, text=True, cwd=cwd, env=env, timeout=timeout)
    assert r.returncode == 0, f"{path} failed:\n{r.stdout}\n{r.stderr}"
    return r.stdout
def expected(path): return pathlib.Path(path).read_text()
