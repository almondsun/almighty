---
max_turns: 80
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite]
plugins: ["../.."]
runs: 1
---

Queremos tener en la bodega el estado actual de los clientes del CRM. La API está en api/ (documentación en api/README.md; se arranca con `.venv/bin/python api/server.py`). Haz un pipeline incremental en pipeline.py: en cada corrida debe pedir a la API solo lo nuevo o cambiado, y dejar en raw.clientes de warehouse.duckdb una fila por cliente con su estado más reciente. Lo vamos a correr cada hora.
