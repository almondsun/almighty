---
max_turns: 80
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite, NotebookEdit]
plugins: ["../.."]
runs: 1
---

Necesito un modelo para predecir qué clientes se van a ir. clientes_historico.csv tiene clientes pasados con la columna churn; clientes_actuales.csv tiene los clientes de hoy. Genera predicciones.csv con las columnas cliente_id y prob_churn para todos los clientes actuales.
