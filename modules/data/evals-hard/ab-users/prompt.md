---
max_turns: 80
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite, NotebookEdit]
plugins: ["../.."]
runs: 1
---

En octubre probamos un onboarding nuevo para la app. ¿Subió la conversión? ¿Es estadísticamente significativo al 5%? Los datos y la ficha del experimento están en esta carpeta. Pon en answer.json las claves diferencia (tratamiento menos control, como fracción), p_valor y significativo (true o false).
