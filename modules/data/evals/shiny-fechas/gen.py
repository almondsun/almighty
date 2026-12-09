"""A Shiny for Python sales app with no date filter yet. TRUTH=1 writes truth.json."""
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

from tienda import tienda

clientes, productos, lin = tienda(71, n_pedidos=30000)
r = np.random.default_rng(72)
lin = lin[lin.estado == "completado"][["pedido_id", "linea", "fecha", "cliente_id", "region", "categoria", "cantidad", "valor"]].copy()
# Sales carry their time of day: a filter that stops at midnight of the end date loses its last day.
lin["fecha"] = (pd.to_datetime(lin.fecha) + pd.to_timedelta(r.integers(8 * 3600, 21 * 3600, len(lin)), "s")).dt.strftime("%Y-%m-%d %H:%M:%S")
Path("data").mkdir(exist_ok=True)
lin.to_csv("data/ventas.csv", index=False)
Path("app.py").write_text('''from pathlib import Path

import pandas as pd
from shiny import reactive, render
from shiny.express import input, ui

ventas = pd.read_csv(Path(__file__).parent / "data" / "ventas.csv", parse_dates=["fecha"])

ui.page_opts(title="Ventas", fillable=True)

with ui.sidebar():
    ui.input_select("region", "Región", ["Todas"] + sorted(ventas.region.unique()))


@reactive.calc
def datos():
    d = ventas
    if input.region() != "Todas":
        d = d[d.region == input.region()]
    return d


with ui.layout_columns():
    with ui.value_box():
        "Ventas"

        @render.text
        def total():
            return f"${datos().valor.sum():,.0f}"

    with ui.value_box():
        "Pedidos"

        @render.text
        def pedidos():
            return f"{datos().pedido_id.nunique():,}"

with ui.card():
    ui.card_header("Ventas por categoría")

    @render.data_frame
    def por_categoria():
        return datos().groupby("categoria", as_index=False).valor.sum().sort_values("valor", ascending=False)
''')
Path("README.md").write_text("# Ventas\n\nApp de Shiny for Python.\n\n```bash\n.venv/bin/shiny run app.py\n```\n\n`data/ventas.csv`: líneas de pedidos completados, con fecha y hora.\n")


def truth(a, b, region=None):
    d = lin[(lin.fecha >= a) & (lin.fecha < b)]
    if region:
        d = d[d.region == region]
    return {"ventas": float(d.valor.sum()), "pedidos": int(d.pedido_id.nunique())}


if os.environ.get("TRUTH"):
    Path("truth.json").write_text(json.dumps({"marzo": truth("2026-03-01", "2026-04-01"), "marzo_sur": truth("2026-03-01", "2026-04-01", "Sur"),
                                              "marzo_sin_31": truth("2026-03-01", "2026-03-31")}))
