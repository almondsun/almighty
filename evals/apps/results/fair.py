"""The plugins' fair trial: `packets` builds the blind packets (each C and F run against each D run of the same case,
both passing) and `tally` reads the verdicts. Run from anywhere; the verdict files go beside this script.

    python3 fair.py packets
    python3 fair.py tally verdicts-fair-*.json"""
import json
import random
import re
import shutil
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, "~/.local/share/almighty/evals/apps")
import packets as P

P.FILE_LINES = 2000  # whole diffs: the first Flutter packets were cut and are replaced
CASES = ("android-agp9", "android-edge", "flutter-adaptive")
PART = sys.argv[2:] if sys.argv[1:2] == ["packets"] else []  # packets [case …]: only these cases
OUT = P.home / ".cache" / "apps-review" / "packets-fair"
KEY = P.ARMS_DIR / "review-key-fair.json"
STORE = P.ARMS_DIR / "review-verdicts-fair.json"


def runs():
    """{(case, arm): [graded rows in run order]}"""
    got = {}
    for line in open(P.ARMS_DIR / "results.jsonl"):
        r = json.loads(line)
        if r["case"] in CASES and r["arm"] in "CDF" and r.get("outcome") == "graded":
            got.setdefault((r["case"], r["arm"]), []).append(r)
    return got


def build():
    if STORE.exists():
        sys.exit(f"{STORE} exists: move it and the key aside before rebuilding")
    got, todo = runs(), []
    for case in PART or CASES:
        for arm in "CF":
            for i, x in enumerate(got.get((case, arm), []), 1):
                for j, d in enumerate(got.get((case, "D"), []), 1):
                    if x["verdict"] == d["verdict"] == "pass":
                        todo.append((case, arm, i, j, x, d))
                    else:
                        print(f"left to the judge: {case} {arm}{i} {x['verdict']} against D{j} {d['verdict']}")
    rnd = random.Random(2212)
    rnd.shuffle(todo)
    key = json.loads(KEY.read_text()) if PART and KEY.exists() else {}
    key = {k: v for k, v in key.items() if v["case"] not in PART}
    if OUT.exists() and not key:
        shutil.rmtree(OUT)
    for n, (case, arm, i, j, x, d) in enumerate(todo, max([int(q.name[1:]) for q in OUT.glob("f*")], default=0) + 1):
        pid, two = f"f{n:03d}", [(arm, x), ("D", d)]
        rnd.shuffle(two)
        (OUT / pid).mkdir(parents=True)
        (OUT / pid / "task.md").write_text(P.task(case))
        for letter, (_, row) in zip("AB", two):
            text = P.page(letter, row)
            if re.search(r"emulator -kill \d+", text):  # it had told the emulator to stop: caught while shutting down
                text = re.sub(r"(## Left running when the run ended\n\n).*?(?=\n## )", r"\1nothing\n", text, flags=re.S)
            (OUT / pid / f"{letter}.md").write_text(text)
            for m in P.NAMES.finditer(text):
                print(f"names: {pid}/{letter}: …{text[max(0, m.start() - 60):m.end() + 40]!r}")
        key[pid] = {"case": case, "arm": arm, "run": i, "against": j, "A": two[0][0], "B": two[1][0]}
    KEY.write_text(json.dumps(key, indent=1) + "\n")
    print(len(key), "packets; D in slot A:", sum(k["A"] == "D" for k in key.values()))


def tally(files):
    key, v = json.loads(KEY.read_text()), []
    for f in files:
        v += json.loads(re.sub(r"^```(?:json)?|```$", "", open(f).read().strip()).strip())
    dropped = [x["packet"] for x in v if x["packet"] not in key]
    print("replaced packets left out:", dropped)
    v = [x for x in v if x["packet"] in key]
    assert sorted(x["packet"] for x in v) == sorted(key), "a packet lacks a verdict, or has two"
    STORE.write_text(json.dumps(v, indent=1) + "\n")
    per = {}
    for x in sorted(v, key=lambda x: tuple(str(key[x["packet"]][k]) for k in ("arm", "case", "run", "against"))):
        k = key[x["packet"]]
        s = 0 if x["verdict"] == "tie" else 1 if k[x["verdict"]] == k["arm"] else -1
        per.setdefault(k["arm"], {}).setdefault(k["case"], {})[(k["run"], k["against"])] = s
        print(k["arm"], k["run"], "vs D", k["against"], k["case"].ljust(17), {1: "win", 0: "tie", -1: "loss"}[s].ljust(4), x["why"][:420])
    print("slots: A", sum(x["verdict"] == "A" for x in v), "B", sum(x["verdict"] == "B" for x in v), "tie", sum(x["verdict"] == "tie" for x in v))
    for arm, cs in per.items():
        for case, s in cs.items():
            print(arm, case.ljust(17), f"net {sum(s.values()):+d} of {len(s)}", s)


if __name__ == "__main__":
    build() if sys.argv[1:2] == ["packets"] else tally(sys.argv[2:])
