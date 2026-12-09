import json
import sys
from pathlib import Path

from gradelib import check_dashboard, done, truth_dir

work, case = Path(sys.argv[1]), Path(sys.argv[2])
t = json.loads((truth_dir(case) / "truth.json").read_text())
c = t["cur"]
ok, rep = check_dashboard(work, [("semana 2026-11-23", None, {
    "ventas": ("num", c["ventas"]), "margen bruto": ("num", c["margen"]), "clientes activos": ("num", c["activos"]),
    "variación de ventas": ("pct", t["var_ventas"])})], [], shot=work / ".grade-shot.png")
done("pass" if ok else "wrong", rep["misses"], app=rep["app"])
