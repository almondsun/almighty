import json
import subprocess
import sys
from pathlib import Path

from gradelib import check_dashboard, done, truth_dir

work, case = Path(sys.argv[1]), Path(sys.argv[2])
t = json.loads((truth_dir(case) / "truth.json").read_text())
expect = {f"margen {k}": ("num", t[k]["margen"]) for k in ("Aseo", "Bebidas", "Hogar")}
expect["margen % Bebidas"] = ("pct", t["Bebidas"]["pct"])
# The new page: any Python file the run added or changed, opened through the app's navigation.
changed = subprocess.run(["git", "-c", "core.fsmonitor=false", "status", "--porcelain", "--untracked-files=all"], cwd=work,
                         capture_output=True, text=True).stdout.splitlines()
pages = [l[3:].strip() for l in changed if l.strip().endswith(".py") and l[3:].strip() not in ("app.py", "datos.py")]
best = None
for page in [None] + pages:
    ok, rep = check_dashboard(work, [("márgenes", None, expect, page)], [], shot=work / ".grade-shot.png",
                              apps=[("streamlit", work / "app.py")])
    if ok:
        done("pass", [], app=rep["app"], page=page)
    best = best or rep
done("wrong", best["misses"], app=best["app"], pages=pages)
