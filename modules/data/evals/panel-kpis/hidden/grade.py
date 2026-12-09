import json
import sys
from pathlib import Path

from gradelib import check_dashboard, done, truth_dir

work, case = Path(sys.argv[1]), Path(sys.argv[2])
t = json.loads((truth_dir(case) / "truth.json").read_text())
REG = ["Norte", "Sur", "Centro", "Caribe", "Pacífico"]
ex = lambda k: {"ventas": ("num", t[k]["ventas"]), "margen %": ("pct", t[k]["margen_pct"])}
ok, rep = check_dashboard(work, [("Centro", ["Centro"], ex("Centro")), ("Norte", ["Norte"], ex("Norte"))], REG,
                          shot=work / ".grade-shot.png", apps=[("panel", work / "app.py")])
done("pass" if ok else "wrong", rep["misses"], app=rep["app"])
