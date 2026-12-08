---
max_turns: 80
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite, NotebookEdit]
plugins: ["../.."]
runs: 1
---

ventas_detalle.csv es el detalle de ventas de todas las tiendas desde 2024. ¿Cuáles son los 3 productos con más ingresos en 2026, y cuánto suman los ingresos totales de 2026? Pon en answer.json las claves top3 (lista de productos, del mayor al menor) e ingresos_2026.
