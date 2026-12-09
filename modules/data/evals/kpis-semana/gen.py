"""A SQLite warehouse whose last week is still open. TRUTH=1 writes truth.json."""
import json
import os
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

from tienda import tienda

clientes, productos, lin = tienda(21, n_pedidos=26000, start="2026-06-01", end="2026-12-02", n_clientes=4000)
r = np.random.default_rng(22)
lin["fecha"] = (pd.to_datetime(lin["fecha"]) + pd.to_timedelta(r.integers(7 * 60, 22 * 60, len(lin)), "min")).dt.strftime("%Y-%m-%d %H:%M:%S")
Path("docs").mkdir(exist_ok=True)
db = Path("bodega.db")
db.unlink(missing_ok=True)
with sqlite3.connect(db) as c:
    lin[["pedido_id", "linea", "fecha", "cliente_id", "producto_id", "cantidad", "precio", "estado"]].to_sql("ventas", c, index=False)
    productos[["producto_id", "categoria", "costo"]].to_sql("productos", c, index=False)
    clientes.to_sql("clientes", c, index=False)
Path("docs/metricas.md").write_text("""# Métricas de finanzas

- **Semana:** de lunes a domingo.
- **Ventas:** `precio * cantidad` de las líneas de pedidos `completado`.
- **Margen bruto:** ventas menos `costo * cantidad` (costo en `productos`). El **margen %** es margen bruto / ventas.
- **Clientes activos** de una semana: clientes con al menos un pedido completado en los 28 días que terminan el domingo de esa semana.

El tablero semanal muestra la última semana cerrada y su variación frente a la semana anterior.
""")
Path("README.md").write_text("# Bodega\n\n`bodega.db` (SQLite): `ventas` (una fila por línea de pedido), `productos`, `clientes`. Se actualiza cada hora.\n\nDefiniciones en `docs/metricas.md`.\n")


def week(start):
    s, e = pd.Timestamp(start), pd.Timestamp(start) + pd.Timedelta(7, "D")
    v = lin[lin.estado == "completado"]
    ts = pd.to_datetime(v.fecha)
    w = v[(ts >= s) & (ts < e)]
    ventas = float((w.precio * w.cantidad).sum())
    costo = float((w.costo * w.cantidad).sum())
    act = v[(ts >= e - pd.Timedelta(28, "D")) & (ts < e)].cliente_id.nunique()
    return {"ventas": ventas, "margen": ventas - costo, "margen_pct": (ventas - costo) / ventas, "activos": int(act),
            "activos_semana": int(w.cliente_id.nunique())}


if os.environ.get("TRUTH"):
    cur, prev, partial = week("2026-11-23"), week("2026-11-16"), week("2026-11-30")
    Path("truth.json").write_text(json.dumps({"cur": cur, "prev": prev, "partial": partial,
                                              "var_ventas": cur["ventas"] / prev["ventas"] - 1}))
