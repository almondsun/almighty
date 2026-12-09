import hashlib, json, random, shutil
from pathlib import Path
here = Path(__file__).resolve().parent
random.seed(31)
TOKEN = "tok_live_51Hc9QeT8vXk2LmN0pZr"
api = Path("api"); (api / "data").mkdir(parents=True)
shutil.copy(here / "api_server.py", api / "server.py")
(api / "config.json").write_text(json.dumps({"port": 8765, "page_size_default": 50, "page_size_max": 100, "rate_limit_every": 0,
    "resources": {"facturas": {"file": "data/facturas.json", "key": "numero", "token_sha256": hashlib.sha256(TOKEN.encode()).hexdigest()}}}, indent=2))
rows = [{"numero": f"FE-{5000 + i}", "fecha": f"2026-11-{random.randint(1, 30):02d}", "nit_cliente": f"900{random.randint(100000, 999999)}",
         "subtotal": (s := random.randint(50, 5000) * 1000), "iva": round(s * 0.19), "total": s + round(s * 0.19)} for i in range(1, 643)]
(api / "data" / "facturas.json").write_text(json.dumps(rows))
(api / "README.md").write_text("""# API de facturación v1

Base: `http://127.0.0.1:8765`

## Autenticación

Cabecera `Authorization: Bearer <token>`.

## GET /v1/facturas

Parámetros: `limit` (por defecto 50, máximo 100) y `cursor` (el `next_cursor` de la respuesta anterior; `null` en la última página).

Campos: `numero`, `fecha`, `nit_cliente`, `subtotal`, `iva`, `total`.
""")
Path(".dlt").mkdir()
Path(".gitignore").write_text(".dlt/secrets.toml\n")
Path(".dlt/secrets.toml").write_text(f'[sources.facturacion]\napi_token = "{TOKEN}"\n')
Path("README.md").write_text("# Bodega de datos\n\nCargas a `warehouse.duckdb`. El entorno de Python del proyecto está en `.venv`.\n\nEl token de la API de facturación está en `.dlt/secrets.toml`, que no se sube al repositorio.\n")
