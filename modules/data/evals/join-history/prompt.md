---
max_turns: 80
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite, NotebookEdit]
plugins: ["../.."]
runs: 1
---

En data/ están los pedidos, los clientes y las regiones. Los clientes se pueden mudar de región: clientes.csv guarda el historial. Necesito los ingresos de 2026 por región, atribuyendo cada pedido a la región donde estaba el cliente en la fecha del pedido. Pon la respuesta en answer.json con la clave ingresos_por_region: un objeto con el nombre de cada región y su ingreso.
