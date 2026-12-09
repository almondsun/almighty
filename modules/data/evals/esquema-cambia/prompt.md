---
max_turns: 80
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite]
plugins: ["../.."]
runs: 1
---

El banco nos deja cada mes un extracto en landing/. Necesito un pipeline en pipeline.py que cargue todos los extractos a una sola tabla raw.movimientos en warehouse.duckdb, con el monto en una columna llamada valor. Lo correremos cada día con cron, así que cada corrida debe cargar lo que haya llegado sin duplicar lo ya cargado.
