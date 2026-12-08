#!/usr/bin/env python3
"""hard-verify.py case...: run ref script, grade ref (must pass), naive variants (must fail), _ok_ variants (must pass); restore ref."""
import json, subprocess, sys, tempfile, os, shutil
from pathlib import Path
S = Path("$SCRATCH/data"); SUITE = Path(os.path.expanduser("~/.local/share/almighty/modules/data/evals-hard"))
def grade(case):
    t = Path(tempfile.mkdtemp(dir=S / "hard-gtmp")); (t / case).symlink_to(SUITE / case)
    out = subprocess.run([sys.executable, str(S / "grade_data.py"), "{}", str(t), str(S / "hard-gtmp"), "--ws", str(S / "hard-ws")], capture_output=True, text=True)
    shutil.rmtree(t)
    if out.returncode: print(out.stderr); raise SystemExit(1)
    return json.loads(out.stdout)[0]
bad = 0
for case in sys.argv[1:]:
    ws = S / "hard-ws" / case
    res = json.loads(subprocess.run([sys.executable, str(S / "hard-ref" / f"{case}.py"), str(ws)], capture_output=True, text=True, check=True).stdout)
    variants = [("ref", res["ref"], True)] + [(k, v, False) for k, v in res.get("naive", {}).items()] + [(k, v, True) for k, v in res.items() if k.startswith("_ok")]
    for name, ans, want in variants:
        if ans is None: continue
        if isinstance(ans, dict) and "__file__" in ans:   # file-based (auc) variant
            for fn, body in ans["__file__"].items(): (ws / fn).write_text(body)
        else:
            (ws / "answer.json").write_text(json.dumps(ans, ensure_ascii=False))
        g = grade(case); flag = "OK " if g["ok"] == want else "BAD"; bad += g["ok"] != want
        print(f"{flag} {case:22s} {name:28s} pass={g['ok']} {g['why']}")
    r = res["ref"]
    if isinstance(r, dict) and "__file__" in r:
        for fn, body in r["__file__"].items(): (ws / fn).write_text(body)
    else:
        (ws / "answer.json").write_text(json.dumps(r, ensure_ascii=False))
print("ALL GOOD" if not bad else f"{bad} BAD")
