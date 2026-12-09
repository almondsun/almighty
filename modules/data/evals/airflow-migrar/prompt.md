---
max_turns: 80
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite]
plugins: ["../.."]
runs: 1
---

Actualizamos Airflow de la versión 2 a la 3 (está en .venv) y el DAG de dags/reporte_ventas.py ya no carga. Arréglalo sin cambiar lo que hace.
