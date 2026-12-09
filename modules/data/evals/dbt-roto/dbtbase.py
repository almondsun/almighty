"""Shared generator for the dbt cases: a small shop warehouse and a dbt project on it."""
import random
from datetime import date, timedelta
from pathlib import Path

import duckdb
import pandas

REGIONES = ["Andina", "Caribe", "Pacifica", "Orinoquia"]
ESTADOS = ["pagado", "enviado", "entregado", "cancelado"]


def shop(seed, n_clientes=300, n_pedidos=4000):
    rnd = random.Random(seed)
    hist = []
    for c in range(1, n_clientes + 1):
        d = date(2025, rnd.randint(1, 12), rnd.randint(1, 28))
        hist.append((c, rnd.choice(REGIONES), d))
        for _ in range(rnd.choice([0, 0, 0, 1, 1, 2])):
            d = d + timedelta(days=rnd.randint(60, 300))
            hist.append((c, rnd.choice(REGIONES), d))
    pedidos = []
    for i in range(1, n_pedidos + 1):
        f = date(2026, 1, 1) + timedelta(days=rnd.randint(0, 333))
        sub = rnd.randint(20, 900) * 1000
        env = rnd.choice([0, 0, 8000, 12000])
        pedidos.append((i, rnd.randint(1, n_clientes), f, sub, env, sub + env, rnd.choices(ESTADOS, [5, 3, 8, 1])[0]))
    return hist, pedidos


def write_db(path, hist, pedidos, pedidos_cols=None, pedidos_rows=None):
    con = duckdb.connect(str(path))
    con.execute("create schema raw")
    con.execute("create table raw.clientes_historial (cliente_id integer, region varchar, valido_desde date)")
    h = pandas.DataFrame(hist)
    con.execute("insert into raw.clientes_historial select * from h")
    cols = pedidos_cols or "id integer, cliente_id integer, fecha date, subtotal decimal(12,2), envio decimal(12,2), total decimal(12,2), estado varchar"
    con.execute(f"create table raw.pedidos ({cols})")
    rows = pedidos_rows or pedidos
    p = pandas.DataFrame(rows)
    con.execute("insert into raw.pedidos select * from p")
    con.close()


def project(name="tienda"):
    Path("models/staging").mkdir(parents=True)
    Path("models/marts").mkdir(parents=True)
    Path("dbt_project.yml").write_text(f"""name: {name}
version: "1.0.0"
profile: {name}

model-paths: ["models"]
test-paths: ["tests"]
macro-paths: ["macros"]

models:
  {name}:
    staging:
      +materialized: view
    marts:
      +materialized: table
""")
    Path("profiles.yml").write_text(f"""{name}:
  target: dev
  outputs:
    dev:
      type: duckdb
      path: warehouse.duckdb
      schema: main
      threads: 4
""")
    Path("README.md").write_text("""# Modelos de la tienda

Proyecto dbt sobre `warehouse.duckdb` (DuckDB). Los datos crudos están en el esquema `raw`; los modelos se construyen en `main`.

```bash
.venv/bin/dbt build
```
""")
