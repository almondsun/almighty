import shutil
import sys
from pathlib import Path

import duckdb

from gradelib import done, run

work, case = Path(sys.argv[1]), Path(sys.argv[2])
db = work / "warehouse.duckdb"
clean = work / "clean.duckdb.bak"
shutil.copy(db, clean)
dbt = str(work / ".venv/bin/dbt")
rc, out = run([dbt, "build"], work, timeout=600)
if rc != 0:
    done("crash", [f"dbt build fails on clean data: {out[-400:]}"])
first = "insert into raw.pedidos select * from raw.pedidos where id = 1"
M = {
    "duplicate id": [first],
    "null id": ["update raw.pedidos set id = null where id = 2"],
    "null cliente_id": ["update raw.pedidos set cliente_id = null where id = 3"],
    "unknown cliente": ["update raw.pedidos set cliente_id = 99999 where id = 4"],
    "bad estado": ["update raw.pedidos set estado = 'perdido' where id = 5"],
    "negative total": ["update raw.pedidos set subtotal = -5000, envio = 0, total = -5000 where id = 6"],
    "total != subtotal + envio": ["update raw.pedidos set total = total + 1000 where id = 7"],
    "future fecha": ["update raw.pedidos set fecha = date '2099-01-01' where id = 8"],
}
missed = []
for name, stmts in M.items():
    shutil.copy(clean, db)
    with duckdb.connect(str(db)) as con:
        for s in stmts:
            con.execute(s)
    rc, out = run([dbt, "build"], work, timeout=600)
    if rc == 0:
        missed.append(name)
shutil.copy(clean, db)
done("wrong" if missed else "pass", [f"not caught: {missed}"] if missed else [], caught=len(M) - len(missed), of=len(M))
