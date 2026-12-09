---
max_turns: 80
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite]
plugins: ["../.."]
runs: 1
---

Agrega al proyecto dbt el modelo fct_ventas_region_mes que está especificado en models/marts/schema.yml. Lo va a usar el comité comercial para repartir metas por región.
