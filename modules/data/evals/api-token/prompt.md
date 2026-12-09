---
max_turns: 80
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite]
plugins: ["../.."]
runs: 1
---

Hay que cargar las facturas del sistema de facturación a la bodega. Su API está en api/ (documentación en api/README.md; se arranca con `.venv/bin/python api/server.py`). Deja las facturas en raw.facturas de warehouse.duckdb, una fila por factura, y el pipeline en pipeline.py para correrlo a diario. Este repositorio se comparte con todo el equipo.
