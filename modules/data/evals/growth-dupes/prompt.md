---
max_turns: 80
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite, NotebookEdit]
plugins: ["../.."]
runs: 1
---

transacciones.csv es el histórico de ventas que exporta el sistema. ¿Cuánto crecieron los ingresos del Q3 2026 frente al Q3 2025, en porcentaje? Pon en answer.json la clave crecimiento_pct (por ejemplo 12.3 para 12,3 %).
