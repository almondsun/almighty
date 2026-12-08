---
max_turns: 80
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite, NotebookEdit]
plugins: ["../.."]
runs: 1
---

movimientos.csv es el reporte que saca la caja de la tienda. ¿Qué categoría tuvo el mayor ingreso neto (ventas menos devoluciones), cuánto fue, y cuántas devoluciones hubo en total? Pon la respuesta en answer.json con las claves categoria, ingreso_neto y devoluciones.
