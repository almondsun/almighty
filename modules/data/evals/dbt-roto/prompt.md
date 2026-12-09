---
max_turns: 80
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite]
plugins: ["../.."]
runs: 1
---

Desde que el equipo de ingesta actualizó el cargador de pedidos, `dbt build` falla. Arréglalo para que fct_ventas_diarias vuelva a estar bien; finanzas lo usa para el cierre.
