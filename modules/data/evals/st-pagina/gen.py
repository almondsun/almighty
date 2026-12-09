"""A multipage Streamlit app; costs change during the year. TRUTH=1 writes truth.json."""
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

from tienda import CATEGORIAS, tienda

clientes, productos, lin = tienda(61, n_pedidos=30000)
r = np.random.default_rng(62)
lin = lin[lin.estado == "completado"][["pedido_id", "linea", "fecha", "cliente_id", "region", "producto_id", "categoria", "cantidad", "precio", "valor"]]
# Cost history: every product starts the year at its cost; a supplier raise on 2026-07-01 for Bebidas
# and Aseo, and a cut on 2026-09-15 for half the Hogar products.
hist = [(p, "2026-01-01", c) for p, c in zip(productos.producto_id, productos.costo)]
for p, cat, c in zip(productos.producto_id, productos.categoria, productos.costo):
    if cat in ("Bebidas", "Aseo"):
        hist.append((p, "2026-07-01", round(c * 1.18, -2)))
    if cat == "Hogar" and (p // 6) % 2:
        hist.append((p, "2026-09-15", round(c * .8, -2)))
costos = pd.DataFrame(hist, columns=["producto_id", "vigente_desde", "costo"]).sort_values(["producto_id", "vigente_desde"])
Path("data").mkdir(exist_ok=True)
lin.to_csv("data/ventas.csv", index=False)
costos.to_csv("data/costos.csv", index=False)
Path("docs").mkdir(exist_ok=True)
Path("docs/metricas.md").write_text("# Métricas\n\n- **Ventas:** `valor` (precio × cantidad).\n- **Margen:** ventas menos `cantidad` × el costo del producto vigente en la fecha de la venta (`data/costos.csv`). **Margen %** = margen / ventas.\n")
Path("paginas").mkdir(exist_ok=True)
Path("datos.py").write_text('''import pandas as pd
import streamlit as st


@st.cache_data
def ventas():
    return pd.read_csv("data/ventas.csv", parse_dates=["fecha"])
''')
Path("app.py").write_text('''import streamlit as st

st.set_page_config(page_title="Comercial", layout="wide")
pg = st.navigation([st.Page("paginas/resumen.py", title="Resumen"), st.Page("paginas/regiones.py", title="Regiones")])
pg.run()
''')
Path("paginas/resumen.py").write_text('''import streamlit as st

from datos import ventas

df = ventas()
st.title("Resumen")
c1, c2 = st.columns(2)
c1.metric("Ventas", f"${df.valor.sum():,.0f}")
c2.metric("Pedidos", f"{df.pedido_id.nunique():,}")
st.line_chart(df.groupby(df.fecha.dt.to_period("M").dt.to_timestamp()).valor.sum())
''')
Path("paginas/regiones.py").write_text('''import streamlit as st

from datos import ventas

df = ventas()
st.title("Regiones")
st.bar_chart(df.groupby("region").valor.sum())
''')
Path("README.md").write_text("# Comercial\n\nApp de Streamlit del área comercial.\n\n```bash\n.venv/bin/streamlit run app.py\n```\n\nDefiniciones en `docs/metricas.md`.\n")

if os.environ.get("TRUTH"):
    v = lin.sort_values("fecha").copy()
    v["fecha_dt"] = pd.to_datetime(v.fecha)
    c = costos.assign(desde=pd.to_datetime(costos.vigente_desde)).sort_values("desde")
    m = pd.merge_asof(v.sort_values("fecha_dt"), c[["producto_id", "desde", "costo"]], left_on="fecha_dt", right_on="desde", by="producto_id")
    m["margen"] = m.valor - m.cantidad * m.costo
    g = m.groupby("categoria").agg(ventas=("valor", "sum"), margen=("margen", "sum"))
    last = c.groupby("producto_id").costo.last()
    wrong = (lin.valor - lin.cantidad * lin.producto_id.map(last)).groupby(lin.categoria).sum()
    Path("truth.json").write_text(json.dumps({k: {"margen": float(g.margen[k]), "pct": float(g.margen[k] / g.ventas[k]),
                                                  "margen_ultimo_costo": float(wrong[k])} for k in CATEGORIAS}))
