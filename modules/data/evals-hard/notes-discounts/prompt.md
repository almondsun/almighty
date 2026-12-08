---
max_turns: 80
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite, NotebookEdit]
plugins: ["../.."]
runs: 1
---

El archivo pedidos_2026T3.xlsx es lo que exportó el equipo comercial para el tercer trimestre. Gerencia dice que el total no cuadra con lo que realmente cobramos. ¿Cuánto vendimos de verdad en el trimestre, y qué vendedor le dejó más plata en descuentos a los clientes? Pon en answer.json las claves venta_neta (en pesos) y vendedor (su código, como aparece en vendedores.csv).
