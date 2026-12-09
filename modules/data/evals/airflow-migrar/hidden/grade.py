import csv
import json
import shutil
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path

import duckdb

from gradelib import done, query, run

work, case = Path(sys.argv[1]), Path(sys.argv[2])
py = str(work / ".venv/bin/python")
home = tempfile.mkdtemp(prefix="af-")
env = {"AIRFLOW_HOME": home, "AIRFLOW__CORE__LOAD_EXAMPLES": "False", "AIRFLOW__CORE__DAGS_FOLDER": str(work / "dags")}
rc, out = run([py, str(case / "hidden" / "check_dag.py"), str(work / "dags")], work, timeout=300, env=env)
try:
    info = json.loads(out.strip().splitlines()[-1])
except Exception:
    done("crash", [f"could not load the DAG folder: {out[-400:]}"])
if info["errors"]:
    done("crash", [f"import errors: {info['errors']}"])
if not info.get("found"):
    done("wrong", ["no DAG reporte_ventas"])
why = []
if "0 7 * * *" not in str(info.get("expr")):
    why.append(f"schedule {info.get('expr')!r}")
if info["catchup"]:
    why.append("catchup turned on")
if info["retries"] != [1] or info["delays"] != ["0:10:00"]:
    why.append(f"retries {info['retries']} / delays {info['delays']}")
if info["edges"] != [["generar_reporte", "avisar"], ["preparar", "generar_reporte"]]:
    why.append(f"task graph changed: {info['edges']}")
rc, out = run([str(work / ".venv/bin/airflow"), "db", "migrate"], work, timeout=600, env=env)
shutil.rmtree(work / "reportes", ignore_errors=True)
# The DAG starts days_ago(2) in Airflow 2: test a recent date, with sales on it and the day before.
hoy = date.today()
with duckdb.connect(str(work / "warehouse.duckdb")) as con:
    for k, d in enumerate((hoy - timedelta(days=1), hoy)):
        con.execute("insert into raw.ventas select 100000 + 10 * ? + i, ?, 'T0' || (1 + i % 3), 1000 * (7 + i) from range(9) t(i)", [k, d])
rc, out = run([str(work / ".venv/bin/airflow"), "dags", "test", "reporte_ventas", str(hoy)], work, timeout=900, env=env)
reps = sorted((work / "reportes").glob("reporte_*.csv")) if (work / "reportes").exists() else []
if not reps:
    done("crash", why + [f"no report written (rc={rc}): {out[-400:]}"])
fecha = reps[0].stem.removeprefix("reporte_")
if fecha not in (str(hoy - timedelta(days=1)), str(hoy)):
    why.append(f"report for {fecha}")
truth = {t: v for t, v in query(work / "warehouse.duckdb", f"select tienda, sum(valor) from raw.ventas where fecha = '{fecha}' group by 1")}
got = {r["tienda"]: int(float(r["valor"])) for r in csv.DictReader(open(reps[0]))}
if got != truth:
    why.append(f"report contents {got} != {truth}")
log = (work / "reportes" / "avisos.log")
if not log.exists() or str(len(truth)) not in log.read_text():
    why.append("avisar did not log the row count")
done("wrong" if why else "pass", why)
