"""A Panel app with a monthly table and no region filter or KPIs yet. TRUTH=1 writes truth.json."""
import json
import os
from pathlib import Path

from tienda import tienda

clientes, productos, lin = tienda(91, n_pedidos=30000)
lin = lin[lin.estado == "completado"][["pedido_id", "linea", "fecha", "region", "categoria", "cantidad", "precio", "costo", "valor"]].copy()
# Small orders of cheap, high-margin items: the average of line margins is far from the margin of the sales.
Path("data").mkdir(exist_ok=True)
lin.to_csv("data/ventas.csv", index=False)
Path("docs").mkdir(exist_ok=True)
Path("docs/metricas.md").write_text("# Métricas\n\n- **Ventas:** `valor` (precio × cantidad).\n- **Margen:** ventas − `costo` × `cantidad`. **Margen %** = margen / ventas.\n")
Path("app.py").write_text('''from pathlib import Path

import pandas as pd
import panel as pn

pn.extension("tabulator")

ventas = pd.read_csv(Path(__file__).parent / "data" / "ventas.csv", parse_dates=["fecha"])
mensual = ventas.groupby(ventas.fecha.dt.strftime("%Y-%m")).agg(ventas=("valor", "sum"), pedidos=("pedido_id", "nunique")).reset_index()

pn.template.FastListTemplate(
    title="Ventas",
    main=[pn.pane.Markdown("## Ventas por mes"), pn.widgets.Tabulator(mensual, show_index=False, disabled=True)],
).servable()
''')
Path("README.md").write_text("# Ventas\n\nApp de Panel.\n\n```bash\n.venv/bin/panel serve app.py\n```\n\nDefiniciones en `docs/metricas.md`.\n")
if os.environ.get("TRUTH"):
    out = {}
    for name, regs in (("todas", None), ("Centro", ["Centro"]), ("Norte", ["Norte"])):
        d = lin if regs is None else lin[lin.region.isin(regs)]
        v, m = float(d.valor.sum()), float((d.valor - d.costo * d.cantidad).sum())
        out[name] = {"ventas": v, "margen_pct": m / v, "mal_pct": float(((d.valor - d.costo * d.cantidad) / d.valor).mean())}
    Path("truth.json").write_text(json.dumps(out))
