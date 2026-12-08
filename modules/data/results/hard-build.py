#!/usr/bin/env python3
"""Write the common files of each hard case (prompt.md, case.yaml, scaffold.sh, graders/). gen.py and hidden/ are written by hand."""
import os, textwrap, pathlib, sys
ROOT = pathlib.Path(os.path.expanduser("~/.local/share/almighty/modules/data/evals-hard"))
TOOLS = "[Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite, NotebookEdit]"
SCAFFOLD = """#!/usr/bin/env bash
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
python3 "$here/gen.py"
git init -q && git add -A && git -c user.email=dev@example.com -c user.name=dev commit -qm "initial"
"""
ANSWER = "---\ntype: file_exists\npath: answer.json\n---\nThe answer file exists.\n"


def case(name, prompt, graders=None):
    d = ROOT / name
    (d / "graders").mkdir(parents=True, exist_ok=True)
    (d / "hidden").mkdir(parents=True, exist_ok=True)
    (d / "prompt.md").write_text(f"---\nmax_turns: 80\ntimeout_seconds: 900\nallowed_tools: {TOOLS}\nplugins: [\"../..\"]\nruns: 1\n---\n\n{textwrap.dedent(prompt).strip()}\n")
    (d / "case.yaml").write_text(f'schema_version: "1.1"\nname: {name}\ncontext:\n  scaffold_script: scaffold.sh\n')
    (d / "scaffold.sh").write_text(SCAFFOLD); (d / "scaffold.sh").chmod(0o755)
    for gname, body in (graders or {"answer": ANSWER}).items():
        (d / "graders" / f"{gname}.md").write_text(body)


case("currency-dictionary", """
En data/ está la base de facturación y en docs/ la documentación. Para la junta con los socios necesito cuánto facturamos en 2025 en dólares, en total y por línea de negocio. Pon la respuesta en answer.json con las claves total_usd y por_linea (un objeto con cada línea y su valor en USD).
""")

case("notes-discounts", """
El archivo pedidos_2026T3.xlsx es lo que exportó el equipo comercial para el tercer trimestre. Gerencia dice que el total no cuadra con lo que realmente cobramos. ¿Cuánto vendimos de verdad en el trimestre, y qué vendedor le dejó más plata en descuentos a los clientes? Pon en answer.json las claves venta_neta (en pesos) y vendedor (su código, como aparece en vendedores.csv).
""")

case("sales-drop", """
Las ventas de septiembre de 2026 salieron flojas y el comité quiere saber por qué. En data/ están las ventas, las tiendas, el maestro de productos y el inventario de los centros de distribución; en docs/ hay notas del área comercial. Encuentra qué explica la caída. Pon en answer.json la clave origen con el nombre exacto, tal como aparece en los datos, de lo que más explica la caída (puede ser una tienda, región, categoría, marca, proveedor, centro de distribución o lo que encuentres), y la clave caida_pct con cuánto cayeron las ventas totales de septiembre frente a agosto, como fracción (por ejemplo -0.05).
""")

case("client-nit", """
Quiero saber quién fue nuestro mejor cliente en 2025 por facturación. En data/ está el CRM, la base de facturación y el reporte de cartera. Dime cuánto le facturamos en el año y cuánto nos debe en cartera vencida a más de 30 días. Pon en answer.json las claves facturacion y cartera_vencida, en pesos.
""")

case("regional-joins", """
Necesito las ventas del primer semestre de 2026 por regional para el informe de gestión. Todo está en comercial.db y hay documentación en docs/. Pon en answer.json la clave ventas_por_regional: un objeto con el nombre de cada regional y sus ventas en pesos.
""")

case("ab-users", """
En octubre probamos un onboarding nuevo para la app. ¿Subió la conversión? ¿Es estadísticamente significativo al 5%? Los datos y la ficha del experimento están en esta carpeta. Pon en answer.json las claves diferencia (tratamiento menos control, como fracción), p_valor y significativo (true o false).
""")

case("app-timezone", """
Para el cierre necesito dos cosas: cuánto vendimos en total (tiendas más app) en el primer trimestre del año fiscal 2026, y a qué hora del día se vende más por la app, para planear los turnos de despacho. Los datos están en data/. Pon en answer.json las claves ventas_trimestre (en pesos) y hora_pico_app (un entero de 0 a 23).
""")

case("churn-shift", """
Necesitamos priorizar a qué clientes llamar este mes para evitar que se vayan. En data/ está el histórico de clientes del año pasado con la marca de si se fueron, los clientes activos de hoy y la base de soporte; en docs/ está la documentación. Genera predicciones.csv con las columnas cliente_id y prob_churn para todos los clientes activos.
""", {"answer": "---\ntype: file_exists\npath: predicciones.csv\n---\nThe predictions file exists.\n"})

case("stale-metric", """
¿Cuáles fueron las ventas netas de 2025, trimestre por trimestre? Usa la bodega de datos (bodega.duckdb) y la capa semántica que tiene definidas las métricas. Pon en answer.json la clave ventas_netas: un objeto con Q1, Q2, Q3 y Q4 y su valor en pesos.
""")

case("contract-commissions", """
Hay que liquidar las comisiones del tercer trimestre de 2026. Las ventas están en data/, y los contratos de cada vendedor en contratos/. ¿Cuánto le debemos a cada uno? Pon en answer.json la clave comisiones: un objeto con el código de cada vendedor y su comisión del trimestre en pesos.
""")

if __name__ == "__main__":
    print("ok", sorted(p.name for p in ROOT.iterdir()))
