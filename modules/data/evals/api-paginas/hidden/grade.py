import json
import sys
from pathlib import Path

from gradelib import done, query, run, server, table_exists, truth_dir

work, case = Path(sys.argv[1]), Path(sys.argv[2])
latest = {}
for r in json.loads((truth_dir(case) / "api" / "data" / "pedidos.json").read_text()):
    if r["id"] not in latest or r["version"] > latest[r["id"]]["version"]:
        latest[r["id"]] = r
n, total = len(latest), sum(r["total"] for r in latest.values())
db = work / "warehouse.duckdb"


def check(stage):
    if not table_exists(db, "raw", "pedidos"):
        return [f"{stage}: no raw.pedidos"]
    cnt, ids, s = query(db, "select count(*), count(distinct id), sum(total) from raw.pedidos")[0]
    why = []
    if ids != n:
        why.append(f"{stage}: {ids} distinct ids, expected {n}")
    if cnt != ids:
        why.append(f"{stage}: {cnt} rows for {ids} ids (duplicates)")
    if s is None or abs(float(s) - total) > 1:
        why.append(f"{stage}: sum(total)={s}, expected {total}")
    return why


first = check("as left")
if not (work / "pipeline.py").exists():
    done("wrong", first + ["no pipeline.py"])
with server(work, case):
    rc, out = run([str(work / ".venv/bin/python"), "pipeline.py"], work, timeout=600)
if rc != 0:
    done("crash", first + [f"rerun failed rc={rc}: {out[-300:]}"])
second = check("after rerun")
done("wrong" if first or second else "pass", first + second)
