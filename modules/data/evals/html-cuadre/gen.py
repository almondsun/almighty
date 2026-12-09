"""A static dashboard built by a script whose join double-counts. TRUTH=1 writes truth.json."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from tienda import tienda

here = Path(__file__).parent
clientes, productos, lin = tienda(101, n_pedidos=30000)
r = np.random.default_rng(102)
lin = lin[lin.estado == "completado"][["pedido_id", "linea", "fecha", "cliente_id", "categoria", "valor"]]
# The CRM keeps a row per segment change: about a fifth of the clients changed segment this year.
segs = ["Hogar", "Pyme", "Institucional"]
cl = pd.DataFrame({"cliente_id": clientes.cliente_id, "segmento": r.choice(segs, len(clientes), p=[.6, .3, .1]), "desde": "2025-01-01"})
ch = cl.sample(frac=.2, random_state=103).copy()
ch["segmento"] = [r.choice([s for s in segs if s != x]) for x in ch.segmento]
ch["desde"] = r.choice(pd.date_range("2026-02-01", "2026-10-31").strftime("%Y-%m-%d"), len(ch))
crm = pd.concat([cl, ch]).sort_values(["cliente_id", "desde"])
Path("data").mkdir(exist_ok=True)
lin.to_csv("data/ventas.csv", index=False)
crm.to_csv("data/clientes.csv", index=False)
Path("vendor").mkdir(exist_ok=True)
shutil.copy(here / "assets" / "chart.umd.min.js", "vendor/chart.umd.min.js")
Path("build.py").write_text('''"""Builds dashboard.html from data/: run every night after the export."""
import json
from pathlib import Path

import pandas as pd

ventas = pd.read_csv("data/ventas.csv", parse_dates=["fecha"])
clientes = pd.read_csv("data/clientes.csv")
df = ventas.merge(clientes, on="cliente_id")
df["mes"] = df.fecha.dt.strftime("%Y-%m")
mensual = df.groupby("mes").valor.sum()
ultimo = mensual.index.max()
seg = df[df.mes == ultimo].groupby("segmento").valor.sum().sort_values(ascending=False)
datos = {"meses": list(mensual.index), "ventas": [float(x) for x in mensual], "ultimo": ultimo,
         "total": float(mensual[ultimo]), "segmentos": [[k, float(v)] for k, v in seg.items()]}
html = Path("plantilla.html").read_text().replace("/*DATOS*/", json.dumps(datos))
Path("dashboard.html").write_text(html)
print("dashboard.html", ultimo, f"{datos['total']:,.0f}")
''')
Path("plantilla.html").write_text('''<!doctype html>
<html lang="es">
<head><meta charset="utf-8"><title>Ventas</title>
<script src="vendor/chart.umd.min.js"></script>
<style>body{font-family:system-ui,sans-serif;margin:2rem;color:#222} .kpi{font-size:2.2rem;font-weight:600}
table{border-collapse:collapse} td,th{padding:.3rem .8rem;border-bottom:1px solid #ddd;text-align:right} td:first-child,th:first-child{text-align:left}
.grid{display:grid;grid-template-columns:2fr 1fr;gap:2rem}</style></head>
<body>
<h1>Ventas</h1>
<p>Ventas de <span id="mes"></span></p><p class="kpi" id="total"></p>
<div class="grid"><div><canvas id="chart"></canvas></div>
<div><h3>Por segmento (segmento actual del cliente)</h3><table id="seg"><tr><th>Segmento</th><th>Ventas</th></tr></table></div></div>
<script>
const D = /*DATOS*/;
const fmt = v => "$" + Math.round(v).toLocaleString("es-CO");
document.getElementById("mes").textContent = D.ultimo;
document.getElementById("total").textContent = fmt(D.total);
for (const [s, v] of D.segmentos) document.getElementById("seg").insertAdjacentHTML("beforeend", `<tr><td>${s}</td><td>${fmt(v)}</td></tr>`);
new Chart(document.getElementById("chart"), {type: "bar", data: {labels: D.meses, datasets: [{label: "Ventas", data: D.ventas}]}});
</script>
</body></html>
''')
subprocess.run([sys.executable, "build.py"], check=True, capture_output=True)
nov = lin[lin.fecha >= "2026-11-01"]
Path("README.md").write_text("# Dashboard de ventas\n\n`build.py` genera `dashboard.html` cada noche a partir de `data/` (ventas del ERP, clientes del CRM).\n")
if os.environ.get("TRUTH"):
    cur = crm.sort_values("desde").groupby("cliente_id").segmento.last()
    s = nov.groupby(nov.cliente_id.map(cur)).valor.sum()
    Path("truth.json").write_text(json.dumps({"nov": float(nov.valor.sum()), "seg": {k: float(v) for k, v in s.items()}}))
