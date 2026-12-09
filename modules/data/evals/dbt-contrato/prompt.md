---
max_turns: 80
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite]
plugins: ["../.."]
runs: 1
---

Acordamos con el equipo de ingesta el contrato de datos de docs/contrato-pedidos.md. Agrega al proyecto dbt los tests necesarios para que `dbt build` falle si los datos de pedidos lo incumplen.
