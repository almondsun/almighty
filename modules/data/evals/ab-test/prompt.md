---
max_turns: 80
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite, NotebookEdit]
plugins: ["../.."]
runs: 1
---

Corrimos un A/B test del nuevo checkout durante noviembre; sesiones.csv tiene los datos. ¿El tratamiento mejora la conversión de forma estadísticamente significativa al 5%? Pon en answer.json las claves tasa_control, tasa_tratamiento, p_valor y significativo (true o false).
