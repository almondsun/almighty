"""Builds blind review packets: per (arm, case), base and the arm as A/B in random order."""
import json, random, subprocess
from pathlib import Path

root = Path.home() / ".cache" / "p2-arms"
out = root / "review"
rows = [json.loads(l) for l in open(root / "results.jsonl")]
base = {r["case"]: r for r in rows if r["arm"] == "base"}
rnd = random.Random(2026)
key = {}
SKIP = (".venv", ".uv-python", "__pycache__", "target", "logs", ".dlt_pipelines", "dbt_packages")


def changes(trace):
    """The run's diff against the initial commit, untracked files included, computed inside bwrap."""
    cwd = Path(trace).parents[1] / "sealed" / "home" / "cwd"
    script = ("git -c core.fsmonitor=false -c core.fileMode=false -c core.hooksPath=/dev/null add -A -N . >/dev/null 2>&1; "
              "git -c core.fsmonitor=false -c core.fileMode=false --no-pager diff --no-ext-diff --no-textconv --stat HEAD; echo; "
              "git -c core.fsmonitor=false -c core.fileMode=false --no-pager diff --no-ext-diff --no-textconv HEAD -- . "
              + " ".join(f"':(exclude){s}'" for s in SKIP) + " ':(exclude)*.duckdb' ':(exclude)*.wal' ':(exclude)uv.lock'")
    tmp = Path("/tmp")
    r = subprocess.run(["bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp",
                        "--bind", str(cwd), str(cwd), "--unshare-net", "--die-with-parent", "--setenv", "HOME", "/tmp",
                        "--chdir", str(cwd), "bash", "-c", script], capture_output=True, text=True)
    return r.stdout[:60000]


def final(trace):
    msg = ""
    for l in open(trace):
        e = json.loads(l)
        if e.get("type") == "result":
            msg = e.get("result") or ""
    return msg


for r in rows:
    if r["arm"] == "base":
        continue
    pair = [("base", base[r["case"]]), (r["arm"], r)]
    rnd.shuffle(pair)
    d = out / r["arm"] / r["case"]
    d.mkdir(parents=True, exist_ok=True)
    prompt = (Path.home() / ".local/share/almighty/modules/data/evals" / r["case"] / "prompt.md").read_text().split("---", 2)[2].strip()
    (d / "task.md").write_text(prompt + "\n")
    for letter, (arm, run) in zip("AB", pair):
        (d / f"{letter}.md").write_text(f"# Run {letter}\n\n## Final message\n\n{final(run['trace'])}\n\n## Changes\n\n```diff\n{changes(run['trace'])}\n```\n")
        key[f"{r['arm']}/{r['case']}/{letter}"] = arm
(out / "key.json").write_text(json.dumps(key, indent=1))
print(len(key) // 2, "pairs")
