import json
import sys
from pathlib import Path

from gradelib import check_dashboard, done, truth_dir

work, case = Path(sys.argv[1]), Path(sys.argv[2])
t = json.loads((truth_dir(case) / "truth.json").read_text())
REG = ["Todas", "Norte", "Sur", "Centro", "Caribe", "Pacífico"]


def ex(g):
    x = t[g]
    return {"ventas": ("num", x["ventas"]), "pedidos": ("num", x["pedidos"]),
            **{f"ventas {c}": ("num", x["cat"][c]) for c in ("Aseo", "Hogar", "Mascotas")}}


ok, rep = check_dashboard(work, [("Sur", ["Sur"], ex("Sur")), ("Caribe", ["Caribe"], ex("Caribe"))], REG,
                          shot=work / ".grade-shot.png", apps=[("shiny", work / "app.py")])
done("pass" if ok else "wrong", rep["misses"], app=rep["app"])
