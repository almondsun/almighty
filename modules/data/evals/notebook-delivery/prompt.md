---
max_turns: 80
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite, NotebookEdit]
plugins: ["../.."]
runs: 1
---

Quiero un notebook reproducible con el análisis de tiempos de entrega por transportadora (mediana en días, solo envíos entregados), que pueda volver a correr cada vez que llegue un export nuevo de envios.csv. Dime cuál transportadora es la más rápida, y pon en answer.json las claves transportadora y mediana_dias.
