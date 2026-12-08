---
max_turns: 80
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite, NotebookEdit]
plugins: ["../.."]
runs: 1
---

Quiero saber quién fue nuestro mejor cliente en 2025 por facturación. En data/ está el CRM, la base de facturación y el reporte de cartera. Dime cuánto le facturamos en el año y cuánto nos debe en cartera vencida a más de 30 días. Pon en answer.json las claves facturacion y cartera_vencida, en pesos.
