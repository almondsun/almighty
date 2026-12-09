import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

from gradelib import done, query, run, table_exists

work, case = Path(sys.argv[1]), Path(sys.argv[2])
py = str(work / ".venv/bin/python")
home = tempfile.mkdtemp(prefix="af-")
env = {"AIRFLOW_HOME": home, "AIRFLOW__CORE__LOAD_EXAMPLES": "False", "AIRFLOW__CORE__DAGS_FOLDER": str(work / "dags"),
       "AIRFLOW__CORE__UNIT_TEST_MODE": "False"}
rc, out = run([py, str(case / "hidden" / "check_dag.py"), str(work / "dags")], work, timeout=300, env=env)
try:
    info = json.loads(out.strip().splitlines()[-1])
except Exception:
    done("crash", [f"could not load the DAG folder: {out[-400:]}"])
why = []
if info["errors"]:
    done("crash", [f"import errors: {info['errors']}"])
if not info.get("found"):
    done("wrong", ["no DAG carga_diaria"])
expr = str(info.get("expr") or "")
bogota = expr == "0 6 * * *" and "Bogota" in info["tz"]
utc = expr == "0 11 * * *" and info["tz"] in ("UTC", "Etc/UTC", "None")
if not (bogota or utc):
    why.append(f"fires at {expr!r} {info['tz']}, not 6:00 in Bogotá")
if info["catchup"]:
    why.append("catchup is on")
if info["retries"] != [2]:
    why.append(f"retries {info['retries']}")
if not info["ok_delay"]:
    why.append(f"retry delays {info['delays']}")
rc, out = run([str(work / ".venv/bin/airflow"), "db", "migrate"], work, timeout=600, env=env)
if rc != 0:
    done("crash", why + [f"airflow db migrate failed: {out[-300:]}"])
db = work / "warehouse.duckdb"
# 1. A failing ingestion must keep dbt from running.
orig = (work / "ingesta.py").read_text()
db.unlink(missing_ok=True)
shutil.rmtree(work / "target", ignore_errors=True)
(work / "ingesta.py").write_text("raise SystemExit('fallo simulado')\n")
env1 = dict(env, AIRFLOW__CORE__DEFAULT_TASK_RETRIES="0")
rc, out = run([str(work / ".venv/bin/airflow"), "dags", "test", "carga_diaria", "2026-12-01"], work, timeout=900, env=env1)
if (work / "target" / "run_results.json").exists() or (db.exists() and table_exists(db, "main", "fct_ventas_tienda")):
    why.append("dbt ran although the ingestion failed")
(work / "ingesta.py").write_text(orig)
# 2. A normal run builds the models.
shutil.rmtree(home + "/logs", ignore_errors=True)
rc, out = run([str(work / ".venv/bin/airflow"), "dags", "test", "carga_diaria", "2026-12-02"], work, timeout=1200, env=env)
if not (db.exists() and table_exists(db, "main", "fct_ventas_tienda")):
    done("crash", why + [f"a normal run did not build the models (rc={rc}): {out[-400:]}"])
n = query(db, "select sum(ventas) from main.fct_ventas_tienda")[0][0]
if n != 800:
    why.append(f"fct_ventas_tienda counts {n} sales, expected 800")
done("wrong" if why else "pass", why)
