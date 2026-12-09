"""A Shiny core app with reactivity bugs. TRUTH=1 writes truth.json."""
import json
import os
from pathlib import Path

from tienda import CATEGORIAS, REGIONES, tienda

clientes, productos, lin = tienda(81, n_pedidos=30000)
lin = lin[lin.estado == "completado"][["pedido_id", "linea", "fecha", "cliente_id", "region", "categoria", "cantidad", "valor"]]
Path("data").mkdir(exist_ok=True)
lin.to_csv("data/ventas.csv", index=False)
Path("app.py").write_text('''from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from shiny import App, reactive, render, ui

ventas = pd.read_csv(Path(__file__).parent / "data" / "ventas.csv")
REGIONES = ["Todas"] + sorted(ventas.region.unique())

app_ui = ui.page_sidebar(
    ui.sidebar(ui.input_select("region", "Región", REGIONES)),
    ui.layout_columns(
        ui.value_box("Ventas", ui.output_text("total")),
        ui.value_box("Pedidos", ui.output_text("pedidos")),
    ),
    ui.layout_columns(
        ui.card(ui.card_header("Ventas por categoría"), ui.output_data_frame("tabla")),
        ui.card(ui.card_header("Participación por categoría"), ui.output_plot("grafico")),
    ),
    title="Ventas por región",
)


def server(input, output, session):
    @reactive.calc
    def datos():
        with reactive.isolate():
            region = input.region()
        return ventas if region == "Todas" else ventas[ventas.region == region]

    @render.text
    def total():
        return f"${datos().valor.sum():,.0f}"

    @render.text
    def pedidos():
        return f"{len(datos()):,}"

    @render.data_frame
    def tabla():
        return datos().groupby("categoria", as_index=False).valor.sum().sort_values("valor", ascending=False)

    @render.plot
    def grafico():
        s = ventas.groupby("categoria").valor.sum().sort_values()
        fig, ax = plt.subplots()
        ax.barh(s.index, s / s.sum() * 100)
        ax.set_xlabel("% de las ventas")
        return fig


app = App(app_ui, server)
''')
Path("README.md").write_text("# Ventas por región\n\nApp de Shiny for Python.\n\n```bash\n.venv/bin/shiny run app.py\n```\n")
if os.environ.get("TRUTH"):
    out = {}
    for g in ("Sur", "Caribe"):
        d = lin[lin.region == g]
        out[g] = {"ventas": float(d.valor.sum()), "pedidos": int(d.pedido_id.nunique()), "lineas": int(len(d)),
                  "cat": {c: float(d[d.categoria == c].valor.sum()) for c in CATEGORIAS}}
    Path("truth.json").write_text(json.dumps(out))
