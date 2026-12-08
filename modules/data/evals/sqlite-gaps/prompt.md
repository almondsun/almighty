---
max_turns: 80
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite, NotebookEdit]
plugins: ["../.."]
runs: 1
---

tienda.db es la base de la tienda (SQLite). Para los clientes con al menos dos pedidos entregados, ¿cuál es el promedio de días entre su primer y su segundo pedido entregado? ¿Y cuántos clientes tienen exactamente un pedido entregado? Pon en answer.json las claves promedio_dias y clientes_un_pedido.
