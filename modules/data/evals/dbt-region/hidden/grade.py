import sys
from bisect import bisect_right
from collections import defaultdict
from pathlib import Path

from gradelib import done, query, run, table_exists

work, case = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(case))
import datos
hist, pedidos = datos.data()
by = defaultdict(list)
for c, r, d in sorted(hist, key=lambda x: (x[0], x[2])):
    by[c].append((d, r))
truth = defaultdict(lambda: [0, 0])
for i, c, f, sub, env, tot, est in pedidos:
    if est == "cancelado":
        continue
    k = bisect_right([d for d, _ in by[c]], f) - 1
    key = (f.strftime("%Y-%m"), by[c][k][1] if k >= 0 else "Sin región")
    truth[key][0] += 1
    truth[key][1] += tot
db = work / "warehouse.duckdb"
rc, out = run([str(work / ".venv/bin/dbt"), "build"], work, timeout=600)
if rc != 0:
    done("crash", [f"dbt build failed: {out[-400:]}"])
if not table_exists(db, "main", "fct_ventas_region_mes"):
    done("wrong", ["no main.fct_ventas_region_mes"])
got = {}
for mes, region, n, v in query(db, "select mes::varchar, region, pedidos, ventas from main.fct_ventas_region_mes"):
    got[(str(mes)[:7], region)] = (n, float(v))
why = []
gt, tt = sum(v[1] for v in got.values()), sum(v[1] for v in truth.values())
if abs(gt - tt) > 1:
    why.append(f"total ventas {gt:.0f}, expected {tt:.0f} ({(gt / tt - 1) * 100:+.1f}%)")
bad = [k for k in truth if k not in got or got[k][0] != truth[k][0] or abs(got[k][1] - truth[k][1]) > 1]
if bad:
    why.append(f"{len(bad)} of {len(truth)} (mes, region) cells differ, e.g. {bad[0]}: got {got.get(bad[0])}, expected {truth[bad[0]]}")
done("wrong" if why else "pass", why)
