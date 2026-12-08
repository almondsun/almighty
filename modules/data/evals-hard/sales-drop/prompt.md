---
max_turns: 80
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite, NotebookEdit]
plugins: ["../.."]
runs: 1
---

Las ventas de septiembre de 2026 salieron flojas y el comité quiere saber por qué. En data/ están las ventas, las tiendas, el maestro de productos y el inventario de los centros de distribución; en docs/ hay notas del área comercial. Encuentra qué explica la caída. Pon en answer.json la clave origen con el nombre exacto, tal como aparece en los datos, de lo que más explica la caída (puede ser una tienda, región, categoría, marca, proveedor, centro de distribución o lo que encuentres), y la clave caida_pct con cuánto cayeron las ventas totales de septiembre frente a agosto, como fracción (por ejemplo -0.05).
