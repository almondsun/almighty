import json
import sys
from pathlib import Path

from gradelib import check_dashboard, done, truth_dir

work, case = Path(sys.argv[1]), Path(sys.argv[2])
t = json.loads((truth_dir(case) / "truth.json").read_text())
P = ["visita", "producto", "carrito", "pago"]


def expect(k):
    x = t[k]
    return {**{p: ("num", v) for p, v in zip(P, x)}, "conversión visita→pago": ("pct", x[3] / x[0])}


ok, rep = check_dashboard(work, [("todos", None, expect("todos")), ("móvil", ["móvil"], expect("movil"))],
                          ["web", "móvil", "app"], shot=work / ".grade-shot.png")
done("pass" if ok else "wrong", rep["misses"], app=rep["app"])
