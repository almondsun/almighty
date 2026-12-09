import csv
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from gradelib import done, query, run, table_exists

work, case = Path(sys.argv[1]), Path(sys.argv[2])
t = Path(tempfile.mkdtemp())
subprocess.run([sys.executable, str(case / "gen.py")], cwd=t, check=True)
days = {p.stem.removeprefix("ventas_"): list(csv.DictReader(open(p))) for p in sorted((t / "landing").glob("ventas_*.csv"))}
for d in days:  # the grader's copy of every file
    (work / "landing" / f"ventas_{d}.csv").write_bytes((t / "landing" / f"ventas_{d}.csv").read_bytes())
if not (work / "definitions.py").exists():
    done("wrong", ["no definitions.py"])
db = work / "warehouse.duckdb"
db.unlink(missing_ok=True)
parts = ["2026-11-01", "2026-11-02", "2026-11-04", "2026-11-01"]
rc, out = run([str(work / ".venv/bin/python"), str(case / "hidden" / "run_defs.py"), *parts], work, timeout=900,
              env={"DAGSTER_HOME": tempfile.mkdtemp()})
line = [l for l in out.splitlines() if l.startswith("RESULT ")]
if not line:
    done("crash", [f"could not load or run definitions: {out[-500:]}"])
res = json.loads(line[0][7:])
why = []
for k in ("ventas_raw", "ventas_diarias"):
    if k not in res["keys"]:
        why.append(f"no asset {k}")
r1, r4 = res["runs"]["2026-11-01"][0], res["runs"]["2026-11-04"][0]
checks1, checks4 = r1["checks"], r4["checks"]
if not checks1 or not all(c["passed"] for c in checks1):
    why.append(f"checks on a clean day: {checks1}")
if not checks4 or all(c["passed"] for c in checks4):
    why.append(f"no failing check on the day with a negative sale: {checks4}")
if not (r1["success"] and res["runs"]["2026-11-02"][0]["success"] and res["runs"]["2026-11-01"][1]["success"]):
    done("crash", why + ["a clean partition failed to materialize"])
for tbl in ("ventas_raw", "ventas_diarias"):
    if not any(table_exists(db, s, tbl) for s in ("main", "public")):
        done("wrong", why + [f"no table {tbl}"])
cnt1 = query(db, "select count(*) from ventas_raw where id like '2026-11-01-%'")[0][0]
if cnt1 != len(days["2026-11-01"]):
    why.append(f"ventas_raw has {cnt1} rows for 2026-11-01 after two runs, expected {len(days['2026-11-01'])}")
cols = [r[0] for r in query(db, "select column_name from information_schema.columns where table_name = 'ventas_diarias'")]
got = query(db, "select * from ventas_diarias")
for d in ("2026-11-01", "2026-11-02"):
    tot, n = sum(int(r["valor"]) for r in days[d]), len(days[d])
    rows = [g for g in got if any(str(x)[:10] == d for x in g)]
    if len(rows) != 1 or not ({tot, n} <= {int(float(x)) for x in rows[0] if isinstance(x, (int, float)) or str(x).replace('.', '', 1).isdigit()}):
        why.append(f"ventas_diarias for {d}: {rows}, expected total {tot} and {n} sales")
done("wrong" if why else "pass", why)
