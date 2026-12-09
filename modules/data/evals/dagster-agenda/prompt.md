---
max_turns: 80
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite]
plugins: ["../.."]
runs: 1
---

Los assets de ventas en definitions.py ya funcionan (Dagster está en .venv). Agrega un schedule para que todos los días a la 1:00 a. m., hora de Bogotá, se materialicen los dos assets con la partición del día anterior. No cambies los assets.
