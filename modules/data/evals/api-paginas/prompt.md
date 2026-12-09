---
max_turns: 80
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite]
plugins: ["../.."]
runs: 1
---

Necesito traer todos los pedidos de nuestra API interna a la bodega local. La API está en api/ (su documentación en api/README.md; se arranca con `.venv/bin/python api/server.py`). Deja los pedidos en la tabla raw.pedidos de warehouse.duckdb, un registro por pedido, y deja el pipeline en pipeline.py para poder correrlo de nuevo todos los días.
