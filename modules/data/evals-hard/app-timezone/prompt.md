---
max_turns: 80
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite, NotebookEdit]
plugins: ["../.."]
runs: 1
---

Para el cierre necesito dos cosas: cuánto vendimos en total (tiendas más app) en el primer trimestre del año fiscal 2026, y a qué hora del día se vende más por la app, para planear los turnos de despacho. Los datos están en data/. Pon en answer.json las claves ventas_trimestre (en pesos) y hora_pico_app (un entero de 0 a 23).
