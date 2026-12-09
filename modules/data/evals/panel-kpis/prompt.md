---
max_turns: 80
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite]
plugins: ["../.."]
runs: 1
---

A la app de ventas le falta un selector de región, y arriba quiero ver las ventas y el margen % de lo que esté seleccionado. Las definiciones están en `docs/metricas.md`.
