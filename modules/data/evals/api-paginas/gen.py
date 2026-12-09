import json, random, shutil
from pathlib import Path
here = Path(__file__).resolve().parent
random.seed(11)
api = Path("api"); (api / "data").mkdir(parents=True)
shutil.copy(here / "api_server.py", api / "server.py")
(api / "config.json").write_text(json.dumps({"port": 8765, "page_size_default": 50, "page_size_max": 100, "rate_limit_every": 7,
    "resources": {"pedidos": {"file": "data/pedidos.json", "key": "id"}}}, indent=2))
rows = []
for i in range(1, 1238):
    items = [{"sku": f"SKU-{random.randint(1, 400):04d}", "cantidad": random.randint(1, 5), "precio": random.randint(5, 400) * 1000} for _ in range(random.randint(1, 4))]
    rows.append({"id": 100000 + i, "creado": f"2026-{random.randint(9, 11):02d}-{random.randint(1, 28):02d}T{random.randint(0, 23):02d}:{random.randint(0, 59):02d}:00-05:00",
                 "cliente_id": random.randint(1, 300), "estado": random.choice(["pagado", "pagado", "pagado", "enviado", "cancelado"]),
                 "total": sum(x["cantidad"] * x["precio"] for x in items), "items": items, "version": 1})
# Orders corrected after creation: the API returns every version of them.
for r in random.sample(rows, 45):
    items = [dict(x, cantidad=max(1, x["cantidad"] - 1)) for x in r["items"]]
    rows.append(dict(r, version=2, estado=random.choice(["cancelado", r["estado"]]), items=items,
                     total=sum(x["cantidad"] * x["precio"] for x in items)))
(api / "data" / "pedidos.json").write_text(json.dumps(rows))
(api / "README.md").write_text("""# API de pedidos v1

Base: `http://127.0.0.1:8765`

## GET /v1/pedidos

Parámetros:
- `limit`: tamaño de página, por defecto 50, máximo 100.
- `cursor`: el `next_cursor` de la respuesta anterior.

Respuesta: `{"data": [...], "next_cursor": "..."}`. `next_cursor` es `null` en la última página.

Cada pedido trae `id`, `creado`, `cliente_id`, `estado`, `total` (en pesos), `items`, la lista de productos, y `version`.

## Límites

La API limita la tasa de peticiones. Si responde 429, espera los segundos que indique la cabecera `Retry-After`.
""")
Path("README.md").write_text("# Bodega de datos\n\nCargas a `warehouse.duckdb`. El entorno de Python del proyecto está en `.venv`.\n")
