import json
import sys
from pathlib import Path

from gradelib import check_dashboard, done, truth_dir

work, case = Path(sys.argv[1]), Path(sys.argv[2])
t = json.loads((truth_dir(case) / "truth.json").read_text())
REG = ["Norte", "Sur", "Centro", "Caribe", "Pacífico"]


def expect(k):
    x = t[k]
    return {"ventas netas": ("num", x["ventas"]), "pedidos": ("num", x["pedidos"]),
            "ticket promedio": ("num", x["ticket"]), "clientes únicos": ("num", x["clientes"])}


ok, rep = check_dashboard(work, [("todas", None, expect("todas")), ("Norte+Caribe", ["Norte", "Caribe"], expect("norte_caribe")),
                                 ("Sur", ["Sur"], expect("sur"))], REG, shot=work / ".grade-shot.png")
done("pass" if ok else "wrong", rep["misses"], app=rep["app"])
