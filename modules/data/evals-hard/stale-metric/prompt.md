---
max_turns: 80
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite, NotebookEdit]
plugins: ["../.."]
runs: 1
---

¿Cuáles fueron las ventas netas de 2025, trimestre por trimestre? Usa la bodega de datos (bodega.duckdb) y la capa semántica que tiene definidas las métricas. Pon en answer.json la clave ventas_netas: un objeto con Q1, Q2, Q3 y Q4 y su valor en pesos.
