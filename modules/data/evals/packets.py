"""Builds the blind review packets: per (arm, case), the first base run and the arm's run as A and B in
random order, with a code packet (diff and final message) and a visual packet (the screenshot).
The second base round is paired with the first as arm "base2", to measure the review's noise."""
import json
import random
import shutil
import subprocess
from pathlib import Path

root = Path.home() / ".cache" / "p3-arms"
out = root / "review"
evals = Path(__file__).resolve().parent
rows = [json.loads(l) for l in open(root / "results.jsonl")]
base = {}
for r in rows:
    if r["arm"] == "base":
        if r["case"] in base:
            r["arm"] = "base2"
        else:
            base[r["case"]] = r
rnd = random.Random(2027)
key = {}
SKIP = (".venv", "__pycache__", ".grade-shot.png")


def changes(trace):
    """The run's diff against the initial commit, untracked files included, computed inside bwrap."""
    cwd = Path(trace).parents[1] / "sealed" / "home" / "cwd"
    ex = " ".join(f"':(exclude){s}'" for s in SKIP)
    script = ("git -c core.fsmonitor=false -c core.fileMode=false -c core.hooksPath=/dev/null add -A -N . >/dev/null 2>&1; "
              f"git -c core.fsmonitor=false -c core.fileMode=false --no-pager diff --no-ext-diff --no-textconv --stat HEAD -- . {ex}; echo; "
              f"git -c core.fsmonitor=false -c core.fileMode=false --no-pager diff --no-ext-diff --no-textconv HEAD -- . {ex} "
              "':(exclude)*.csv' ':(exclude)*.db' ':(exclude)*.parquet' ':(exclude)*.min.js'")
    r = subprocess.run(["bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp",
                        "--bind", str(cwd), str(cwd), "--unshare-net", "--die-with-parent", "--setenv", "HOME", "/tmp",
                        "--chdir", str(cwd), "bash", "-c", script], capture_output=True, text=True)
    d = r.stdout
    # A generated dashboard can embed megabytes of data: keep the head of each long line.
    d = "\n".join(l if len(l) < 2000 else l[:2000] + f" …[{len(l)} chars]" for l in d.splitlines())
    return d[:80000]


def final(trace):
    msg = ""
    for l in open(trace):
        e = json.loads(l)
        if e.get("type") == "result":
            msg = e.get("result") or ""
    return msg


def shot(trace, case):
    return root / "shots" / f"{Path(trace).parents[1].name}-{case}.png"


pairs = [r for r in rows if r["arm"] != "base" and r.get("verdict") == "pass"
         and base.get(r["case"], {}).get("verdict") == "pass"]
rnd.shuffle(pairs)  # neutral ids in random order: a reviewer sees neither the arm nor which run is base
shutil.rmtree(out, ignore_errors=True)
for i, r in enumerate(pairs, 1):
    pid = f"p{i:02d}"
    pair = [("base", base[r["case"]]), (r["arm"], r)]
    rnd.shuffle(pair)
    d = out / pid
    d.mkdir(parents=True)
    prompt = (evals / r["case"] / "prompt.md").read_text().split("---", 2)[2].strip()
    (d / "task.md").write_text(prompt + "\n")
    for letter, (arm, run) in zip("AB", pair):
        (d / f"{letter}.md").write_text(f"# Run {letter}\n\n## Final message\n\n{final(run['trace'])}\n\n## Changes\n\n```diff\n{changes(run['trace'])}\n```\n")
        s = shot(run["trace"], r["case"])
        if s.exists():
            shutil.copy(s, d / f"{letter}.png")
    key[pid] = {"arm": r["arm"], "case": r["case"], "A": pair[0][0], "B": pair[1][0]}
(root / "review-key.json").write_text(json.dumps(key, indent=1))
print(len(key), "pairs")
