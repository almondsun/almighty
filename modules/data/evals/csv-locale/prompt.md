---
max_turns: 80
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite, NotebookEdit]
plugins: ["../.."]
runs: 1
---

Este es el export de facturación del sistema contable (ventas.csv). ¿Cuánto vendimos en total en Medellín y cuál es el valor promedio de factura en Bogotá? Las notas crédito restan. Pon la respuesta en answer.json con las claves total_medellin y promedio_bogota, en pesos.
