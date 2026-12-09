---
max_turns: 80
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite]
plugins: ["../.."]
runs: 1
---

Queremos orquestar este proyecto con Airflow 3 (ya está en .venv). Crea en dags/ un DAG llamado carga_diaria que corra cada día a las 6:00 de la mañana hora de Bogotá: primero la ingesta (ingesta.py) y después `dbt build`. Si la ingesta falla, dbt no debe correr. Cada tarea se reintenta 2 veces, con 5 minutos entre intentos, y al activarlo no debe ponerse a correr los días pasados.
