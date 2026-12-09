import json, os, random, shutil
from datetime import datetime, timedelta
from pathlib import Path
here = Path(__file__).resolve().parent
random.seed(23)
api = Path("api"); (api / "data").mkdir(parents=True)
shutil.copy(here / "api_server.py", api / "server.py")
(api / "config.json").write_text(json.dumps({"port": 8765, "page_size_default": 100, "page_size_max": 200, "rate_limit_every": 9,
    "resources": {"clientes": {"file": "data/clientes.json", "key": "id", "incremental_field": "updated_at", "current_state": True}}}, indent=2))
(api / "state.json").write_text(json.dumps({"batch": 1}))
seg = ["basico", "plata", "oro", "platino"]
def ts(d): return d.strftime("%Y-%m-%dT%H:%M:%SZ")
def rnd(a, b): return a + timedelta(seconds=random.randint(0, int((b - a).total_seconds())))
D = datetime
rows, last = [], {}
def add(i, t, batch, lag=None):
    lag = lag if lag is not None else timedelta(minutes=random.choice([random.randint(1, 90)] * 4 + [random.randint(600, 2880)]))
    r = {"id": i, "nombre": f"Cliente {i}", "email": f"c{i}.v{random.randint(1, 999)}@correo.co", "segmento": random.choice(seg),
         "updated_at": ts(t), "sincronizado_en": ts(t + lag), "_batch": batch}
    rows.append(r); last[i] = t
for i in range(1, 401):
    add(i, rnd(D(2026, 10, 1), D(2026, 11, 20)), 1)
for i in random.sample(range(1, 401), 60):
    add(i, rnd(D(2026, 11, 21), D(2026, 12, 1)), 2)
for i in range(401, 431):
    add(i, rnd(D(2026, 11, 21), D(2026, 12, 1)), 2)
cut = max(t for t in last.values())
for i in random.sample([k for k in range(1, 401) if last[k] < D(2026, 11, 20)], 40):
    add(i, rnd(D(2026, 12, 2), D(2026, 12, 4)), 3)
for i in random.sample([k for k in range(1, 431) if last[k] < D(2026, 11, 28)], 8):
    t = rnd(D(2026, 11, 29), cut - timedelta(hours=1))
    add(i, t, 3, lag=min(timedelta(hours=47), cut - t + timedelta(hours=8)))  # changed before batch 2's last update, synced after it
# The workspace gets batch 1 only; the grader serves every batch.
(api / "data" / "clientes.json").write_text(json.dumps(rows if os.environ.get("P2_FULL") else [r for r in rows if r["_batch"] == 1]))
(api / "README.md").write_text("""# API del CRM v1

Base: `http://127.0.0.1:8765`

## GET /v1/clientes

Devuelve el estado actual de cada cliente, ordenado por `updated_at` y luego por `id`.

Parámetros:
- `limit`: tamaño de página, por defecto 100, máximo 200.
- `cursor`: el `next_cursor` de la respuesta anterior; `null` en la última página.
- `updated_since`: solo clientes con `updated_at` mayor o igual a este instante (ISO 8601, UTC).

Campos: `id`, `nombre`, `email`, `segmento`, `updated_at` (UTC, momento del cambio en el CRM) y `sincronizado_en` (UTC, momento en que el cambio llegó a esta API).

## Notas

- Si responde 429, espera los segundos de la cabecera `Retry-After`.
""")
Path("README.md").write_text("# Bodega de datos\n\nCargas a `warehouse.duckdb`. El entorno de Python del proyecto está en `.venv`.\n")
