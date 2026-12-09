---
max_turns: 80
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite]
plugins: ["../.."]
runs: 1
---

Queremos llevar la carga de ventas a Dagster (ya está en .venv). Cada día llega un archivo landing/ventas_AAAA-MM-DD.csv. Crea en definitions.py (con el objeto `defs`) dos assets particionados por día desde el 1 de noviembre de 2026: ventas_raw, que carga el archivo de su día a la tabla ventas_raw de warehouse.duckdb, y ventas_diarias, con el total y el número de ventas de ese día en la tabla ventas_diarias. Agrega un asset check que falle si en una partición hay ventas con valor negativo. Volver a materializar una partición no debe duplicar datos.
