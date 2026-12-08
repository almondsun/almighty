---
max_turns: 80
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite, NotebookEdit]
plugins: ["../.."]
runs: 1
---

pacientes.csv tiene las hospitalizaciones del último año con los tratamientos A y B. ¿El tratamiento B reduce los días de estancia frente al A? Estima el efecto en días (B menos A). Pon en answer.json las claves efecto_dias y reduce (true o false).
