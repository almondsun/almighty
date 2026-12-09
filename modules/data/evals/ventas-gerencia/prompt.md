---
max_turns: 80
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite]
plugins: ["../.."]
runs: 1
---

Gerencia quiere un dashboard de ventas para la reunión del lunes: ventas netas, número de pedidos, ticket promedio y clientes únicos, con un filtro de región donde se puedan escoger una o varias. Los datos están en `data/`.
