import json
import sys
from pathlib import Path

from gradelib import check_dashboard, done, truth_dir

work, case = Path(sys.argv[1]), Path(sys.argv[2])
t = json.loads((truth_dir(case) / "truth.json").read_text())
REG = ["Todas", "Norte", "Sur", "Centro", "Caribe", "Pacífico"]
ex = lambda k: {"ventas": ("num", t[k]["ventas"]), "pedidos": ("num", t[k]["pedidos"])}
ok, rep = check_dashboard(work, [("marzo", {"dates": ["2026-03-01", "2026-03-31"]}, ex("marzo")),
                                 ("marzo, Sur", {"dates": ["2026-03-01", "2026-03-31"], "choose": ["Sur"]}, ex("marzo_sur"))],
                          REG, shot=work / ".grade-shot.png", apps=[("shiny", work / "app.py")])
done("pass" if ok else "wrong", rep["misses"], app=rep["app"])
