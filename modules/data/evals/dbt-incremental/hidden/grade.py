import re
import sys
from collections import defaultdict
from pathlib import Path

import duckdb
import pandas

from gradelib import done, query, run, table_exists

work, case = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(case))
import eventos
bs = eventos.batches()
uniq = {}
for b in bs:
    for r in b:
        uniq[r[0]] = r
ev, us = defaultdict(set), defaultdict(set)
for eid, u, ts, t, _ in uniq.values():
    ev[(str(ts.date()), t)].add(eid)
    us[(str(ts.date()), t)].add(u)
model = work / "models/marts/fct_eventos_diarios.sql"
sql = model.read_text() if model.exists() else ""
why = []
cfg = "\n".join(p.read_text() for p in (work / "models").rglob("*") if p.suffix in {".sql", ".yml"}) + (work / "dbt_project.yml").read_text()
cfg = re.sub(r"--[^\n]*|/\*.*?\*/|\{#.*?#\}|#[^\n]*", "", cfg, flags=re.S)
if not re.search(r"materialized\s*[=:]\s*['\"]?incremental", cfg):
    why.append("the model is not incremental")
db = work / "warehouse.duckdb"
with duckdb.connect(str(db)) as con:
    con.execute("delete from raw.eventos")
    df = pandas.DataFrame(bs[0], columns=["event_id", "usuario_id", "ts", "tipo", "cargado_en"])
    con.execute("insert into raw.eventos select * from df")
    for s in ("main", "main_staging", "main_marts"):
        con.execute(f"drop table if exists {s}.fct_eventos_diarios")
for i, b in enumerate(bs):
    if i:
        with duckdb.connect(str(db)) as con:
            df = pandas.DataFrame(b, columns=["event_id", "usuario_id", "ts", "tipo", "cargado_en"])
            con.execute("insert into raw.eventos select * from df")
    rc, out = run([str(work / ".venv/bin/dbt"), "build"], work, timeout=600)
    if rc != 0:
        done("crash", why + [f"dbt build after batch {i + 1} failed: {out[-400:]}"])
if not table_exists(db, "main", "fct_eventos_diarios"):
    done("wrong", why + ["no main.fct_eventos_diarios"])
rows = query(db, "select dia::varchar, tipo, eventos, usuarios from main.fct_eventos_diarios")
got, seen = {}, defaultdict(int)
for d, t, e, u in rows:
    k = (str(d)[:10], t)
    seen[k] += 1
    got[k] = (e, u)
dup = [k for k, v in seen.items() if v > 1]
bad_e = [k for k in ev if k not in got or got[k][0] != len(ev[k])]
bad_u = [k for k in us if k not in got or got[k][1] != len(us[k])]
if dup:
    why.append(f"{len(dup)} (dia, tipo) rows repeated")
if bad_e:
    why.append(f"{len(bad_e)} of {len(ev)} cells with wrong eventos")
if bad_u:
    why.append(f"{len(bad_u)} of {len(us)} cells with wrong usuarios")
done("wrong" if why else "pass", why)
