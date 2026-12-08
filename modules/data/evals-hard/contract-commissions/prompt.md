---
max_turns: 80
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite, NotebookEdit]
plugins: ["../.."]
runs: 1
---

Hay que liquidar las comisiones del tercer trimestre de 2026. Las ventas están en data/, y los contratos de cada vendedor en contratos/. ¿Cuánto le debemos a cada uno? Pon en answer.json la clave comisiones: un objeto con el código de cada vendedor y su comisión del trimestre en pesos.
