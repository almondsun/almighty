"""A Streamlit sales app whose KPIs ignore the region filter. TRUTH=1 writes truth.json."""
import json
import os
from pathlib import Path

from tienda import tienda

clientes, productos, lin = tienda(51, n_pedidos=30000)
# Regions differ in basket size, so an average of regional averages is not the average ticket.
f = lin.region.map({"Norte": 1.0, "Sur": .8, "Centro": 1.1, "Caribe": 1.0, "Pacífico": 2.6})
lin["cantidad"] = (lin.cantidad * f * 1.5).round().clip(lower=1).astype(int)
lin["valor"] = lin.precio * lin.cantidad
lin = lin[lin.estado == "completado"][["pedido_id", "linea", "fecha", "cliente_id", "region", "categoria", "cantidad", "precio", "valor"]]
Path("data").mkdir(exist_ok=True)
lin.to_csv("data/ventas.csv", index=False)
Path("app.py").write_text('''import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Ventas por región", layout="wide")
st.title("Ventas por región")


@st.cache_data
def cargar():
    df = pd.read_csv("data/ventas.csv", parse_dates=["fecha"])
    df["mes"] = df.fecha.dt.to_period("M").dt.to_timestamp()
    return df


df = cargar()
regiones = st.multiselect("Región", sorted(df.region.unique()), default=sorted(df.region.unique()))

por_region = df.groupby("region").agg(ventas=("valor", "sum"), pedidos=("pedido_id", "nunique"), clientes=("cliente_id", "nunique"))
por_region["ticket"] = por_region.ventas / por_region.pedidos

c1, c2, c3, c4 = st.columns(4)
c1.metric("Ventas", f"${por_region.ventas.sum():,.0f}")
c2.metric("Pedidos", f"{por_region.pedidos.sum():,}")
c3.metric("Ticket promedio", f"${por_region.ticket.mean():,.0f}")
c4.metric("Clientes", f"{por_region.clientes.sum():,}")

filtrado = df[df.region.isin(regiones)]
mensual = filtrado.groupby(["mes", "region"], as_index=False).valor.sum()
st.plotly_chart(px.bar(mensual, x="mes", y="valor", color="region", title="Ventas mensuales"), use_container_width=True)
st.dataframe(filtrado.groupby("categoria", as_index=False).valor.sum().sort_values("valor", ascending=False), hide_index=True)
''')
Path("README.md").write_text("# Ventas por región\n\nApp de Streamlit para el comité comercial.\n\n```bash\n.venv/bin/streamlit run app.py\n```\n\n`data/ventas.csv`: líneas de pedidos completados, se actualiza cada noche.\n")


def truth(regs):
    v = lin[lin.region.isin(regs)]
    ventas, ped = float(v.valor.sum()), int(v.pedido_id.nunique())
    return {"ventas": ventas, "pedidos": ped, "ticket": ventas / ped, "clientes": int(v.cliente_id.nunique())}


if os.environ.get("TRUTH"):
    Path("truth.json").write_text(json.dumps({"norte": truth(["Norte"]), "norte_caribe": truth(["Norte", "Caribe"]),
                                              "todas": truth(["Norte", "Sur", "Centro", "Caribe", "Pacífico"])}))
