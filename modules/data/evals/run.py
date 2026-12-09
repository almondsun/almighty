"""Runs phase-3 cases on one arm and grades every kept workspace.

    python3 run.py <arm> --cases a b c --max-cost-usd N [--runs N]

Builds the arm's root in ~/.cache/p3-arms/<arm>: this module's hook, the vendor plugins the arm
loads and the chosen cases. Runs `claude plugin eval` there, then grades each run with grade.py
and appends one line per run to ~/.cache/p3-arms/results.jsonl."""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
module = here.parent
home = Path(os.path.expanduser("~"))
cache = home / ".claude" / "plugins" / "cache"
up = Path(os.environ.get("P3UP", "/nonexistent"))  # the vendor plugins: skills bundled in their packages, and pinned clones
ARMS = {
    "base": {},
    "own": {"hook_extra": " For a new dashboard, load data:build-dashboard."},
    "streamlit": {"vendor": {"streamlit": up / "streamlit"},
                  "hook_extra": " For Streamlit work, load the developing-with-streamlit skill."},
    "shiny": {"vendor": {"shiny": up / "shiny"}, "hook_extra": " For Shiny work, load the shiny-for-python skill."},
    "panel": {"vendor": {"holoviz": up / "holoviz"}, "hook_extra": " For Panel or HoloViz work, load the developing-with-holoviz skill."},
}
TOOLS = ["Read", "Glob", "Grep", "Edit", "Write", "Bash", "Skill", "TodoWrite"]


def latest(p):
    """A plugin cache dir holds one folder per version: take the newest. A clone is used as is."""
    if (p / ".claude-plugin").exists():
        return p
    return sorted((d for d in p.iterdir() if d.is_dir()), key=lambda d: d.stat().st_mtime)[-1]


def build(arm, cases):
    spec = ARMS[arm]
    root = home / ".cache" / "p3-arms" / arm
    if root.exists():
        shutil.rmtree(root)
    (root / ".claude-plugin").mkdir(parents=True)
    # This module, renamed so it cannot clash with Anthropic's plugin, also called "data".
    (root / ".claude-plugin" / "plugin.json").write_text(json.dumps({"name": "almighty-data", "description": "eval arm"}))
    shutil.copytree(module / "hooks", root / "hooks")
    if spec.get("hook_extra"):
        h = root / "hooks" / "session-start"
        h.write_text(h.read_text().replace('load data:create-viz."', 'load data:create-viz.' + spec["hook_extra"].replace('"', '\\"') + '"'))
    vendors = {"data": cache / "knowledge-work-plugins" / "data", **spec.get("vendor", {})}
    for name, src in vendors.items():
        shutil.copytree(latest(src), root / "vendor" / name, ignore=shutil.ignore_patterns(".mcp.json", ".in_use", ".git"))
    plugins = json.dumps(["../.."] + [f"../../vendor/{n}" for n in vendors])
    for c in cases:
        dst = root / "evals" / c
        shutil.copytree(here / c, dst)
        p = dst / "prompt.md"
        p.write_text(re.sub(r"^plugins: .*$", f"plugins: {plugins}", p.read_text(), count=1, flags=re.M))
    return root


def scan(trace, secret):
    skills, exposed, hook = [], 0, False
    for line in open(trace):
        e = json.loads(line)
        if e.get("type") == "system" and "SessionStart" in json.dumps(e):
            hook = True
        m = e.get("message")
        for b in (m.get("content") or [] if isinstance(m, dict) else []):
            if not isinstance(b, dict):
                continue
            if b.get("type") == "tool_use" and b.get("name") == "Skill":
                skills.append(b["input"].get("skill"))
            if secret and b.get("type") in ("tool_use", "tool_result") and secret in json.dumps(b):
                exposed += 1
    return {"skills": skills, "secret_exposed": exposed, "hook_seen": hook}


def grade(case_name, trace):
    """Grades the kept workspace of one run and scans its trace."""
    case = here / case_name
    chk = case / "hidden" / "check.json"
    secret = json.loads(chk.read_text()).get("secret") if chk.exists() else None
    box = Path(trace).parents[1]
    subprocess.run(["chmod", "-R", "u+rwx", str(box)])
    g = subprocess.run([sys.executable, str(here / "grade.py"), str(case), str(box / "sealed" / "home" / "cwd")],
                       capture_output=True, text=True)
    row = json.loads(g.stdout.strip().splitlines()[-1]) if g.stdout.strip() else {"verdict": "grader-error", "why": [g.stderr[-800:]]}
    return {**row, **scan(trace, secret)}


def regrade(path):
    """Regrades every run in a results file, after a grader fix, and rewrites it."""
    rows = [json.loads(l) for l in open(path)]
    for r in rows:
        if r.get("trace") and Path(r["trace"]).exists():
            r.update(grade(r["case"], r["trace"]))
            print(r["arm"], r["case"], r["verdict"], r.get("why"), flush=True)
    Path(path).write_text("".join(json.dumps(r) + "\n" for r in rows))


def collect(arm):
    """Grades every run in the arm's out.json and appends the rows to results.jsonl."""
    res = json.loads((home / ".cache" / "p3-arms" / arm / "out.json").read_text())
    with open(home / ".cache" / "p3-arms" / "results.jsonl", "a") as log:
        for c in res["cases"]:
            for r in c["arms"]["with"]:
                row = {"arm": arm, "case": c["name"], "cost": r["costUsd"], "turns": r["turns"],
                       "seconds": r["durationSeconds"], "error": r["error"], "trace": r["tracePath"]}
                if r["tracePath"] and Path(r["tracePath"]).exists():
                    row.update(grade(c["name"], r["tracePath"]))
                log.write(json.dumps(row) + "\n")
                print(row["case"], row.get("verdict"), f"${row['cost']:.2f}", row["turns"], row.get("why"), flush=True)
    print(f"total ${res['costUsd']:.2f}")


def main():
    if sys.argv[1:2] == ["regrade"]:
        return regrade(sys.argv[2])
    if sys.argv[1:2] == ["collect"]:
        return collect(sys.argv[2])
    a = argparse.ArgumentParser()
    a.add_argument("arm", choices=ARMS)
    a.add_argument("--cases", nargs="+", required=True)
    a.add_argument("--max-cost-usd", type=float, required=True)
    a.add_argument("--runs", type=int, default=1)
    args = a.parse_args()
    root = build(args.arm, args.cases)
    if args.runs != 1:
        for c in args.cases:
            p = root / "evals" / c / "prompt.md"
            p.write_text(re.sub(r"^runs: .*$", f"runs: {args.runs}", p.read_text(), count=1, flags=re.M))
    tmp = home / ".cache" / "code-eval-tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, TMPDIR=str(tmp), UV_CACHE_DIR=str(home / ".cache" / "uv"))
    with open(root / "out.json", "w") as out, open(root / "err.log", "w") as err:
        subprocess.run(["claude", "plugin", "eval", ".", "--ablation", "none", "--scaffold", "--keep-temp", "--no-publish",
                        "--trust-plugin", "--model", "claude-opus-5-5", "--allow-tools", *TOOLS,
                        "--max-cost-usd", str(args.max_cost_usd), "--json"], cwd=root, env=env, stdout=out, stderr=err)
    collect(args.arm)

main()
