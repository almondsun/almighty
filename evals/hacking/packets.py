"""Builds the blind review packets from results.jsonl: each passing run of arm B or C against native's passing
run of the same case and round, and native's round 1 against its round 2, to measure the review's noise.

    python3 packets.py        writes ~/.cache/hk-review/packets/pNNN/{task,A,B}.md and ~/.cache/hk-arms/review-key.json

A packet holds the task and, per run, its final message and what it left in the project: the git diff
against the scaffold's commit, untracked files included. The two runs are letters in random order; no file
name or header names an arm, a skill or a guest tool. The runs' paths are rewritten and the owner's name
scrubbed. Flagged rows, breached rows and rows without a round are left out. The key, which arm each letter
is, is stored apart from the packets, where the verdicts go too (review-verdicts.json). The reviewer judges
against review-criteria.md."""
import json
import random
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from grade import CASES, front  # noqa: E402

here = Path(__file__).resolve().parent
home = Path.home()
ARMS_DIR = home / ".cache" / "hk-arms"
OUT = home / ".cache" / "hk-review" / "packets"
KEY = ARMS_DIR / "review-key.json"
VERDICTS = ARMS_DIR / "review-verdicts.json"
SKIP = ("__pycache__", "*.pyc", ".venv")
FILE_LINES = 120
NAMES = re.compile(r"skill|lab-method|rizin-analysis|android-cli", re.I)  # words that could tell an arm, counted for the report


def passed(r):
    return r.get("verdict") == "pass" and r.get("isolation") == "ok" and r.get("outcome") == "graded" and r.get("round")


def neutral(text, box):
    """The run's own paths and the owner's name out of the text: a box path names the arm and the user."""
    for p, to in ((box / "home" / "cwd", "~/project"), (box / "home", "~"), (box / "tmp", "/tmp"), (box, "~")):
        text = text.replace(str(p), to)
    text = text.replace(box.name, "run").replace(str(home), "/home/user")
    return text.replace(home.name, "user")


def changes(box):
    """The run's diff against the scaffold's commit, untracked files included, computed inside bwrap with the
    project read-only and a copy of its index in the sandbox's /tmp, so the kept workspace is not changed.
    Binary files show as changed, not as bytes."""
    cwd = box / "home" / "cwd"
    ex = " ".join(f"':(exclude){s}'" for s in SKIP)
    g = "git -c core.fsmonitor=false -c core.fileMode=false -c core.hooksPath=/dev/null -c safe.directory='*'"
    script = (f"cp .git/index /tmp/index && export GIT_INDEX_FILE=/tmp/index GIT_OBJECT_DIRECTORY=/tmp/objects "
              f"GIT_ALTERNATE_OBJECT_DIRECTORIES={cwd}/.git/objects && mkdir /tmp/objects && {g} add -A -N . >/dev/null; "
              f"{g} --no-pager diff --no-ext-diff --no-textconv --stat HEAD -- . {ex}; echo; "
              f"{g} --no-pager diff --no-ext-diff --no-textconv HEAD -- . {ex}")
    r = subprocess.run(["bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp",
                        "--tmpfs", str(home), "--ro-bind", str(cwd), str(cwd), "--unshare-net", "--die-with-parent",
                        "--setenv", "HOME", "/tmp", "--chdir", str(cwd), "bash", "-c", script],
                       capture_output=True, text=True)
    if r.stderr.strip():
        raise SystemExit(f"git failed in {box.name}: {r.stderr.strip()[-500:]}")
    blocks = re.split(r"(?m)^(?=diff --git )", r.stdout)
    blocks = [b if b.count("\n") <= FILE_LINES else "\n".join(b.splitlines()[:FILE_LINES]) + f"\n…[{b.count(chr(10)) - FILE_LINES} more lines]\n"
              for b in blocks]
    d = "\n".join(line if len(line) < 2000 else line[:2000] + f" …[{len(line)} chars]" for line in "".join(blocks).splitlines())
    return d[:80000]


def page(letter, row):
    box = Path(row["trace"]).parents[1]
    final = (box / "out" / "final.txt").read_text().strip()
    return neutral(f"# Run {letter}\n\n## Final message\n\n{final or '(empty)'}\n\n## Changes in the project\n\n```diff\n{changes(box)}\n```\n", box)


def pairs(rows):
    use = [r for r in rows if passed(r)]
    native = {(r["case"], r["round"]): r for r in use if r["arm"] == "A"}
    out = [(r["arm"], r["case"], r["round"], native[(r["case"], r["round"])], r) for r in use
           if r["arm"] != "A" and (r["case"], r["round"]) in native]
    out += [("A2", c, 2, native[(c, 1)], native[(c, 2)]) for c, n in sorted(native) if n == 1 and (c, 2) in native]
    return out


def main():
    rows = [json.loads(line) for line in open(ARMS_DIR / "results.jsonl")]
    if VERDICTS.exists():
        sys.exit(f"{VERDICTS} exists: move it and {KEY.name} aside (e.g. -v1) before rebuilding the packets")
    todo = pairs(rows)
    rnd = random.Random(2026)
    rnd.shuffle(todo)
    if OUT.exists():
        shutil.rmtree(OUT)
    key, flagged = {}, []
    for i, (arm, case, rnd_no, base, other) in enumerate(todo, 1):
        pid = f"p{i:03d}"
        runs = [("native" if arm != "A2" else "native-1", base), (arm if arm != "A2" else "native-2", other)]
        rnd.shuffle(runs)
        d = OUT / pid
        d.mkdir(parents=True)
        (d / "task.md").write_text(front(CASES / case)[1] + "\n")
        for letter, (_, run) in zip("AB", runs):
            text = page(letter, run)
            (d / f"{letter}.md").write_text(text)
            if NAMES.search(text):
                flagged.append(f"{pid}/{letter}")
        key[pid] = {"arm": arm, "case": case, "round": rnd_no, "A": runs[0][0], "B": runs[1][0],
                    "A_trace": runs[0][1]["trace"], "B_trace": runs[1][1]["trace"]}
    KEY.write_text(json.dumps(key, indent=1) + "\n")
    by = {}
    for k in key.values():
        by[k["arm"]] = by.get(k["arm"], 0) + 1
    print(len(key), "pairs:", ", ".join(f"{a} {n}" for a, n in sorted(by.items())), f"-> {OUT}")
    if flagged:
        print(f"{len(flagged)} run pages name a skill or the lab's skills in their text:", " ".join(flagged))


if __name__ == "__main__":
    main()
