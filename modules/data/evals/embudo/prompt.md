---
max_turns: 80
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite]
plugins: ["../.."]
runs: 1
---

Necesito un dashboard del embudo de compra de noviembre: cuántos usuarios llegan a cada paso y la conversión, con un filtro por canal. Los eventos están en `data/eventos.csv`.
