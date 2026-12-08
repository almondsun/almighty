---
max_turns: 80
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite, NotebookEdit]
plugins: ["../.."]
runs: 1
---

pedidos.csv junta los pedidos de la web y de la tienda física. ¿Cuántos pedidos y cuántos ingresos hubo en abril de 2026? Pon la respuesta en answer.json con las claves pedidos e ingresos.
