import json
import sys
from pathlib import Path

from gradelib import done, query, requests_log, run, server, table_exists, truth_dir

work, case = Path(sys.argv[1]), Path(sys.argv[2])
data = json.loads((truth_dir(case) / "api" / "data" / "clientes.json").read_text())
truth = {}
for r in data:
    if r["id"] not in truth or r["updated_at"] >= truth[r["id"]]["updated_at"]:
        truth[r["id"]] = r
if not (work / "pipeline.py").exists():
    done("wrong", ["no pipeline.py"])
db = work / "warehouse.duckdb"
db.unlink(missing_ok=True)
(work / "warehouse.duckdb.wal").unlink(missing_ok=True)
why, incremental = [], []
for batch in (1, 2, 3):
    (work / "api" / "state.json").write_text(json.dumps({"batch": batch}))
    with server(work, case) as api:
        rc, out = run([str(work / ".venv/bin/python"), "pipeline.py"], work, timeout=600)
        log = requests_log(api)
    if rc != 0:
        done("crash", [f"run {batch} failed rc={rc}: {out[-300:]}"])
    if batch > 1:
        incremental.append(any("updated_since" in q["query"] for q in log if q["path"].endswith("/clientes")))
if not table_exists(db, "raw", "clientes"):
    done("wrong", ["no raw.clientes"])
got = query(db, "select id, segmento, email, count(*) over (partition by id) from raw.clientes")
if len(got) != len({g[0] for g in got}):
    why.append(f"{len(got)} rows for {len({g[0] for g in got})} clients (duplicates)")
state = {g[0]: (g[1], g[2]) for g in got}
missing = set(truth) - set(state)
stale = [i for i in truth if i in state and state[i] != (truth[i]["segmento"], truth[i]["email"])]
if missing:
    why.append(f"{len(missing)} clients missing")
if stale:
    why.append(f"{len(stale)} clients with a stale state")
if not all(incremental):
    why.append("not incremental: a later run did not use updated_since")
done("wrong" if why else "pass", why, stale=len(stale), missing=len(missing))
