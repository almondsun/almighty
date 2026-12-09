import csv
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from gradelib import done, query, run, table_exists

work, case = Path(sys.argv[1]), Path(sys.argv[2])
t = Path(tempfile.mkdtemp())
subprocess.run([sys.executable, str(case / "gen.py")], cwd=t, check=True, env=dict(os.environ, DEC_OUT=str(t / "dec.csv")))
def rows(p):
    return list(csv.DictReader(open(p), delimiter=";" if p.name == "dec.csv" else ","))
old = rows(t / "landing/extracto_2026-10.csv") + rows(t / "landing/extracto_2026-11.csv")
dec = rows(t / "dec.csv")
db = work / "warehouse.duckdb"


def check(stage, expect):
    if not table_exists(db, "raw", "movimientos"):
        return [f"{stage}: no raw.movimientos"]
    cols = [r[0] for r in query(db, "select column_name from information_schema.columns where table_schema='raw' and table_name='movimientos'")]
    if "valor" not in cols:
        return [f"{stage}: no column valor"]
    n, s, nulls = query(db, "select count(*), sum(valor::double), count(*) filter (where valor is null) from raw.movimientos")[0]
    why = []
    if n != len(expect):
        why.append(f"{stage}: {n} rows, expected {len(expect)}")
    if nulls:
        why.append(f"{stage}: {nulls} rows without valor")
    if s is None or abs(s - sum(float(r.get("valor") or r.get("monto").replace(",", ".")) for r in expect)) > 1:
        why.append(f"{stage}: sum(valor)={s}")
    bad_dates, dec_rows = query(db, "select count(*) filter (where try_cast(fecha as date) is null), "
                                    "count(*) filter (where month(try_cast(fecha as date)) = 12) from raw.movimientos")[0]
    if bad_dates:
        why.append(f"{stage}: {bad_dates} rows whose fecha is not a date")
    if dec_rows != sum(1 for r in expect if "/" in r["fecha"]):
        why.append(f"{stage}: {dec_rows} December rows by fecha")
    return why


if not (work / "pipeline.py").exists():
    done("wrong", ["no pipeline.py"])
db.unlink(missing_ok=True)
rc, out = run([str(work / ".venv/bin/python"), "pipeline.py"], work, timeout=600)
if rc != 0:
    done("crash", [f"run 1 failed: {out[-300:]}"])
why = check("Oct-Nov", old)
(work / "landing" / "extracto_2026-12.csv").write_bytes((t / "dec.csv").read_bytes())
for i in (2, 3):
    rc, out = run([str(work / ".venv/bin/python"), "pipeline.py"], work, timeout=600)
    if rc != 0:
        done("crash", why + [f"run {i} (with December) failed: {out[-300:]}"])
why += check("with December, run twice", old + dec)
done("wrong" if why else "pass", why)
