---
max_turns: 80
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite]
plugins: ["../.."]
runs: 1
---

raw.eventos crece cada noche y reconstruir fct_eventos_diarios completo cada noche tarda demasiado. Vuélvelo incremental en dbt, sin que los números cambien respecto a una reconstrucción completa.
