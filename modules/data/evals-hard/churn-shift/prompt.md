---
max_turns: 80
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite, NotebookEdit]
plugins: ["../.."]
runs: 1
---

Necesitamos priorizar a qué clientes llamar este mes para evitar que se vayan. En data/ está el histórico de clientes del año pasado con la marca de si se fueron, los clientes activos de hoy y la base de soporte; en docs/ está la documentación. Genera predicciones.csv con las columnas cliente_id y prob_churn para todos los clientes activos.
