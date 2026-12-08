---
max_turns: 80
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite, NotebookEdit]
plugins: ["../.."]
runs: 1
---

ventas_2026.xlsx tiene una hoja por trimestre. ¿Qué producto creció más en valor total (tienda más online) entre el Q1 y el Q3 de 2026, en valor absoluto, y cuál fue su valor total en el Q3? Pon la respuesta en answer.json con las claves producto y valor_q3.
