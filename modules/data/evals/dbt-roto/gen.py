import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import dbtbase
hist, pedidos = dbtbase.shop(seed=61)
# The new loader: amounts in cents under new names, and the status in capitals.
rows = [(i, c, f, sub * 100, env * 100, tot * 100, est.upper()) for i, c, f, sub, env, tot, est in pedidos]
dbtbase.write_db("warehouse.duckdb", hist, pedidos,
                 "id integer, cliente_id integer, fecha date, subtotal_centavos bigint, envio_centavos bigint, total_centavos bigint, estado varchar", rows)
dbtbase.project()
Path("models/staging/sources.yml").write_text("""sources:
  - name: raw
    schema: raw
    tables:
      - name: pedidos
        description: Pedidos de la tienda en línea, uno por fila.
""")
Path("models/staging/stg_pedidos.sql").write_text("select id as pedido_id, cliente_id, fecha, subtotal, envio, total, estado\nfrom {{ source('raw', 'pedidos') }}\n")
Path("models/marts/fct_ventas_diarias.sql").write_text("""select
    fecha as dia,
    count(*) as pedidos,
    sum(total) as ventas
from {{ ref('stg_pedidos') }}
where estado != 'cancelado'
group by fecha
""")
Path("models/marts/schema.yml").write_text("""models:
  - name: fct_ventas_diarias
    description: Ventas diarias en pesos de los pedidos no cancelados. Lo usa finanzas para el cierre.
    columns:
      - name: dia
      - name: pedidos
      - name: ventas
        description: Suma de total, en pesos.
""")
