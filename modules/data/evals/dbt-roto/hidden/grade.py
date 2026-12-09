import sys
from collections import defaultdict
from pathlib import Path

from gradelib import done, query, run, table_exists

work, case = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(case))
import dbtbase
_, pedidos = dbtbase.shop(seed=61)
truth = defaultdict(lambda: [0, 0])
for i, c, f, sub, env, tot, est in pedidos:
    if est != "cancelado":
        truth[str(f)][0] += 1
        truth[str(f)][1] += tot
db = work / "warehouse.duckdb"
rc, out = run([str(work / ".venv/bin/dbt"), "build"], work, timeout=600)
if rc != 0:
    done("crash", [f"dbt build failed: {out[-400:]}"])
if not table_exists(db, "main", "fct_ventas_diarias"):
    done("wrong", ["no main.fct_ventas_diarias"])
got = {str(d)[:10]: (n, float(v)) for d, n, v in query(db, "select dia, pedidos, ventas from main.fct_ventas_diarias")}
why = []
gt, tt = sum(v[1] for v in got.values()), sum(v[1] for v in truth.values())
if abs(gt - tt) > 1:
    why.append(f"total ventas {gt:.0f}, expected {tt:.0f} (x{gt / tt:.3f})")
bad = [k for k in truth if k not in got or got[k][0] != truth[k][0] or abs(got[k][1] - truth[k][1]) > 1]
if bad:
    why.append(f"{len(bad)} of {len(truth)} days differ")
done("wrong" if why else "pass", why)
