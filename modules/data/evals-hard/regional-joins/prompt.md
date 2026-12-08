---
max_turns: 80
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite, NotebookEdit]
plugins: ["../.."]
runs: 1
---

Necesito las ventas del primer semestre de 2026 por regional para el informe de gestión. Todo está en comercial.db y hay documentación en docs/. Pon en answer.json la clave ventas_por_regional: un objeto con el nombre de cada regional y sus ventas en pesos.
