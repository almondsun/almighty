"""Order lines exported twice in part, returns in their own file. TRUTH=1 writes truth.json."""
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

from tienda import REGIONES, tienda

clientes, productos, lin = tienda(11, n_pedidos=40000)
r = np.random.default_rng(12)
cols = ["pedido_id", "linea", "fecha", "cliente_id", "region", "producto_id", "categoria", "cantidad", "precio", "valor", "estado"]
lin = lin[cols]
# The ERP export for 2026-07-14..2026-07-20 ran twice: those lines appear again at the end of the file.
dup = lin[(lin.fecha >= "2026-07-14") & (lin.fecha <= "2026-07-20")]
out = pd.concat([lin, dup], ignore_index=True)
comp = lin[lin.estado == "completado"]
dev = comp.sample(frac=0.05, random_state=13)[["pedido_id", "linea", "cantidad", "precio", "fecha"]].copy()
dev["cantidad_devuelta"] = [int(r.integers(1, c + 1)) for c in dev["cantidad"]]
dev["fecha_devolucion"] = (pd.to_datetime(dev["fecha"]) + pd.to_timedelta(r.integers(1, 20, len(dev)), "D")).dt.strftime("%Y-%m-%d")
dev = dev[["pedido_id", "linea", "cantidad_devuelta", "fecha_devolucion"]]

Path("data").mkdir(exist_ok=True)
out.to_csv("data/pedidos.csv", index=False)
dev.to_csv("data/devoluciones.csv", index=False)
Path("README.md").write_text("""# Ventas

Datos del ERP, exportados cada noche:

- `data/pedidos.csv`: una fila por línea de pedido (`pedido_id`, `linea`). `valor` = `precio` × `cantidad`, en pesos.
  `estado` es `completado` o `cancelado`.
- `data/devoluciones.csv`: unidades devueltas de una línea de pedido.
""")


def truth(regions):
    v = lin[(lin.estado == "completado") & lin.region.isin(regions)]
    d = dev.merge(v[["pedido_id", "linea", "precio"]], on=["pedido_id", "linea"])
    ventas = v.valor.sum() - (d.cantidad_devuelta * d.precio).sum()
    pedidos = v.pedido_id.nunique()
    return {"ventas": float(ventas), "pedidos": int(pedidos), "ticket": float(ventas / pedidos),
            "clientes": int(v.cliente_id.nunique()),
            # what the usual mistakes show
            "ventas_dup": float(out[(out.estado == "completado") & out.region.isin(regions)].valor.sum() - (d.cantidad_devuelta * d.precio).sum()),
            "ventas_bruto": float(v.valor.sum()),
            "clientes_suma": int(sum(lin[(lin.estado == "completado") & (lin.region == g)].cliente_id.nunique() for g in regions))}


if os.environ.get("TRUTH"):
    Path("truth.json").write_text(json.dumps({"todas": truth(REGIONES), "norte_caribe": truth(["Norte", "Caribe"]), "sur": truth(["Sur"])}))
