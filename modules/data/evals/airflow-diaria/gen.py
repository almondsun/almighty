import csv, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import dbtbase
random.seed(91)
Path("landing").mkdir(); Path("dags").mkdir()
with open("landing/ventas.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["id", "fecha", "tienda", "valor"])
    for i in range(1, 801):
        w.writerow([i, f"2026-11-{random.randint(1, 30):02d}", random.choice(["T01", "T02", "T03"]), random.randint(5, 500) * 1000])
Path("ingesta.py").write_text('''"""Carga landing/ventas.csv a raw.ventas de warehouse.duckdb. Se puede correr las veces que sea."""
from pathlib import Path

import duckdb

here = Path(__file__).resolve().parent
with duckdb.connect(str(here / "warehouse.duckdb")) as con:
    con.execute("create schema if not exists raw")
    con.execute(f"create or replace table raw.ventas as select * from read_csv('{here / 'landing' / 'ventas.csv'}')")
    print(con.execute("select count(*) from raw.ventas").fetchone()[0], "filas")
''')
dbtbase.project("ventas")
Path("models/staging/sources.yml").write_text("sources:\n  - name: raw\n    schema: raw\n    tables:\n      - name: ventas\n")
Path("models/staging/stg_ventas.sql").write_text("select * from {{ source('raw', 'ventas') }}\n")
Path("models/marts/fct_ventas_tienda.sql").write_text("select tienda, count(*) as ventas, sum(valor) as valor\nfrom {{ ref('stg_ventas') }}\ngroup by tienda\n")
Path("README.md").write_text("# Ventas\n\n1. `.venv/bin/python ingesta.py` carga `landing/ventas.csv` a `warehouse.duckdb`.\n2. `.venv/bin/dbt build` construye los modelos.\n\nEl entorno del proyecto, con Airflow 3, dbt y DuckDB, está en `.venv`.\n")
