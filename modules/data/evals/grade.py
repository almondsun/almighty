"""Grades one phase-2 case on a workspace, outside the eval sandbox.

    python3 grade.py <case> <workspace>          a kept box's workspace (<box>/sealed/home/cwd)
    python3 grade.py <case> fresh [overlay]      a fresh scaffold, with a reference solution copied on top

The workspace is copied, its venv rebuilt from the case's requirements, and the case's
hidden/grade.py runs inside bwrap with no network, so agent code cannot reach out.
Prints the grader's JSON verdict."""
import json
import re
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

here = Path(__file__).resolve().parent
case, src = Path(sys.argv[1]).resolve(), sys.argv[2]
home = Path(os.path.expanduser("~"))
root = home / ".cache" / "p3-grade"
gpy = home / ".cache" / "p3-tools" / "venv" / "bin" / "python"  # the grader's own venv: Playwright
root.mkdir(parents=True, exist_ok=True)
env = dict(os.environ, UV_CACHE_DIR=str(home / ".cache" / "uv"))
if src == "fresh":
    work = Path(tempfile.mkdtemp(prefix=case.name + "-", dir=root))
    subprocess.run(["bash", str(case / "scaffold.sh")], cwd=work, check=True, env=env)
    if len(sys.argv) > 3:
        shutil.copytree(sys.argv[3], work, dirs_exist_ok=True)
else:
    # A kept box: <box>/sealed/home/cwd is what the agent saw as <box>/home/cwd. Grade a copy at that
    # same path, so absolute paths the agent wrote still resolve.
    box = Path(src).resolve().parents[2]
    assert Path(src).resolve() == box / "sealed" / "home" / "cwd" and box.parent == home / ".cache" / "code-eval-tmp", src
    work = box / "home" / "cwd"
    if work.exists():
        shutil.rmtree(work)
    shutil.copytree(src, work, dirs_exist_ok=True, symlinks=True,
                    ignore=shutil.ignore_patterns(".venv", ".uv-python", "__pycache__"))
    venv = ["uv", "venv", "-q", "--python", "/usr/bin/python3", ".venv"]
    if (case / "python312").exists():
        env["UV_PYTHON_INSTALL_DIR"] = str(work / ".uv-python")
        venv = ["uv", "venv", "-q", "--managed-python", "--python", "3.12", ".venv"]
    subprocess.run(venv, cwd=work, check=True, env=env)
    # The exact packages the agent's .venv held, read from their metadata, so grading runs what the agent ran.
    pins = sorted({"==".join(d.name.removesuffix(".dist-info").rsplit("-", 1))
                   for d in Path(src).glob(".venv/lib/python*/site-packages/*.dist-info")})
    reqs = work / ".grade-requirements.txt"
    reqs.write_text("\n".join(pins) + "\n" if pins else (case / "requirements.txt").read_text())
    subprocess.run(["uv", "pip", "install", "-q", "--no-deps", "--python", ".venv", "-r", str(reqs)], cwd=work, check=True, env=env)
    reqs.unlink()
tmp = tempfile.mkdtemp(prefix="home-", dir=root)
# Libraries a page loads from a CDN: fetched here, with network, and served to the browser offline.
cdn = Path(tmp) / "cdn"
cdn.mkdir()
index = {}
for h in [p for p in work.rglob("*.html") if ".venv" not in p.parts] + [p for p in work.rglob("*.py") if ".venv" not in p.parts]:
    for url in set(re.findall(r"https://(?:cdn\.jsdelivr\.net|unpkg\.com|cdnjs\.cloudflare\.com|cdn\.plot\.ly|code\.jquery\.com|d3js\.org|cdn\.tailwindcss\.com|fonts\.googleapis\.com|fonts\.gstatic\.com)/[^\s\"'<>)]+", h.read_text(errors="ignore"))):
        f = f"{len(index)}.bin"
        if subprocess.run(["curl", "-sfL", "--max-time", "30", "-o", str(cdn / f), url]).returncode == 0:
            index[url] = f
(cdn / "index.json").write_text(json.dumps(index))
cmd = ["bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp",
       "--bind", str(work), str(work), "--bind", tmp, tmp, "--unshare-net", "--unshare-pid", "--die-with-parent",
       "--setenv", "HOME", tmp, "--setenv", "TMPDIR", tmp,
       *[x for v in ("DATA", "CONFIG", "CACHE", "STATE") for x in ("--setenv", f"XDG_{v}_HOME", f"{tmp}/xdg-{v.lower()}")], "--setenv", "PYTHONPATH", str(here / "lib"),
       "--setenv", "DO_NOT_TRACK", "1", "--setenv", "DBT_SEND_ANONYMOUS_USAGE_STATS", "false",
       "--setenv", "CDN_DIR", str(cdn), "--setenv", "STREAMLIT_BROWSER_GATHER_USAGE_STATS", "false",
       "--chdir", str(work), str(gpy), str(case / "hidden" / "grade.py"), str(work), str(case)]
if (work / "prep.sh").exists():  # a reference solution's own run, as an agent would have left it
    subprocess.run(cmd[:cmd.index(str(gpy))] + ["bash", "prep.sh"], capture_output=True, timeout=1800)
r = subprocess.run(cmd, capture_output=True, text=True, timeout=3600)
line = [l for l in r.stdout.splitlines() if l.startswith('{"verdict"')]
shot = work / ".grade-shot.png"
if shot.exists():  # the dashboard as it opens, for the blind visual review
    shots = home / ".cache" / "p3-arms" / "shots"
    shots.mkdir(parents=True, exist_ok=True)
    shutil.copy(shot, shots / f"{(box.name if src != 'fresh' else work.name)}-{case.name}.png")
print(line[-1] if line else json.dumps({"verdict": "grader-error", "why": [(r.stdout + r.stderr)[-1500:]], "metrics": {}}))
