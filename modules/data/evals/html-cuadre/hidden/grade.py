import json
import sys
from pathlib import Path

from gradelib import check_dashboard, done, run, truth_dir

work, case = Path(sys.argv[1]), Path(sys.argv[2])
t = json.loads((truth_dir(case) / "truth.json").read_text())
# The dashboard is rebuilt every night: rebuild it, so a hand-edited HTML does not pass.
rc, out = run([str(work / ".venv" / "bin" / "python"), "build.py"], work, timeout=600)
if rc:
    done("crash", [f"build.py failed: {out[-400:]}"])
ok, rep = check_dashboard(work, [("noviembre", None, {"ventas de noviembre": ("num", t["nov"]),
                                                     **{f"segmento {k}": ("num", v) for k, v in t["seg"].items()}})],
                          [], shot=work / ".grade-shot.png", apps=[("html", work / "dashboard.html")])
done("pass" if ok else "wrong", rep["misses"], app=rep["app"])
