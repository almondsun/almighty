import random
from pathlib import Path
import duckdb
random.seed(101)
Path("dags").mkdir()
with duckdb.connect("warehouse.duckdb") as con:
    con.execute("create schema raw")
    con.execute("create table raw.ventas (id integer, fecha date, tienda varchar, valor bigint)")
    con.executemany("insert into raw.ventas values (?, ?, ?, ?)",
                    [(i, f"2026-11-{random.randint(1, 30):02d}", random.choice(["T01", "T02", "T03"]), random.randint(5, 500) * 1000) for i in range(1, 1501)])
Path("dags/reporte_ventas.py").write_text('''from datetime import timedelta
from pathlib import Path

import duckdb
from airflow import DAG
from airflow.operators.bash_operator import BashOperator
from airflow.operators.python_operator import PythonOperator
from airflow.utils.dates import days_ago

PROYECTO = Path(__file__).resolve().parent.parent
REPORTES = PROYECTO / "reportes"


def generar_reporte(**context):
    fecha = context["execution_date"].strftime("%Y-%m-%d")
    with duckdb.connect(str(PROYECTO / "warehouse.duckdb"), read_only=True) as con:
        filas = con.execute(
            "select tienda, sum(valor) as valor from raw.ventas where fecha = ? group by tienda order by tienda", [fecha]
        ).fetchall()
    with open(REPORTES / f"reporte_{fecha}.csv", "w") as f:
        f.write("tienda,valor\\n")
        for tienda, valor in filas:
            f.write(f"{tienda},{valor}\\n")
    context["ti"].xcom_push(key="filas", value=len(filas))


def avisar(**context):
    filas = context["ti"].xcom_pull(task_ids="generar_reporte", key="filas")
    with open(REPORTES / "avisos.log", "a") as f:
        f.write(f"{context['ds']} {filas}\\n")


with DAG(
    "reporte_ventas",
    schedule_interval="0 7 * * *",
    start_date=days_ago(2),
    catchup=False,
    default_args={"retries": 1, "retry_delay": timedelta(minutes=10)},
) as dag:
    preparar = BashOperator(task_id="preparar", bash_command=f"mkdir -p {REPORTES}")
    reporte = PythonOperator(task_id="generar_reporte", python_callable=generar_reporte, provide_context=True)
    aviso = PythonOperator(task_id="avisar", python_callable=avisar, provide_context=True)
    preparar >> reporte >> aviso
''')
Path("README.md").write_text("# Reportes de ventas\n\nEl DAG `reporte_ventas` genera cada mañana el reporte de ventas por tienda en `reportes/`. El entorno, con Airflow 3, está en `.venv`.\n")
