---
max_turns: 80
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite, NotebookEdit]
plugins: ["../.."]
runs: 1
---

¿Cuál fue el churn de septiembre de 2026? Usa suscripciones.csv. Pon el resultado en answer.json con la clave churn, como fracción entre 0 y 1.
