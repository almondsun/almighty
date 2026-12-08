---
max_turns: 80
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite, NotebookEdit]
plugins: ["../.."]
runs: 1
---

En data/ está la base de facturación y en docs/ la documentación. Para la junta con los socios necesito cuánto facturamos en 2025 en dólares, en total y por línea de negocio. Pon la respuesta en answer.json con las claves total_usd y por_linea (un objeto con cada línea y su valor en USD).
