---
max_turns: 80
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite, NotebookEdit]
plugins: ["../.."]
runs: 1
---

plot.py genera grafica.png con los ingresos mensuales, pero la gráfica salió rara. La dirección la quiere en millones de pesos. Arréglala y regenera grafica.png. En answer.json pon la clave mejor_mes (AAAA-MM) y su valor en millones con la clave valor_millones.
