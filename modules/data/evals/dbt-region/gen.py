import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import datos, dbtbase
hist, pedidos = datos.data()
dbtbase.write_db("warehouse.duckdb", hist, pedidos)
dbtbase.project()
Path("models/staging/sources.yml").write_text("""sources:
  - name: raw
    schema: raw
    tables:
      - name: pedidos
        description: Pedidos de la tienda en línea, uno por fila.
      - name: clientes_historial
        description: Región de cada cliente; una fila nueva cada vez que el cliente cambia de región.
""")
Path("models/staging/stg_pedidos.sql").write_text("select id as pedido_id, cliente_id, fecha, subtotal, envio, total, estado\nfrom {{ source('raw', 'pedidos') }}\n")
Path("models/staging/stg_clientes.sql").write_text("select cliente_id, region, valido_desde\nfrom {{ source('raw', 'clientes_historial') }}\n")
Path("models/marts/fct_pedidos.sql").write_text("select * from {{ ref('stg_pedidos') }}\nwhere estado != 'cancelado'\n")
Path("models/marts/schema.yml").write_text("""models:
  - name: fct_pedidos
    description: Pedidos válidos (sin cancelados).
  - name: fct_ventas_region_mes
    description: >
      Ventas por mes y región, para repartir metas comerciales. Solo pedidos no cancelados.
      La región de un pedido es la región que tenía el cliente en la fecha del pedido;
      si no se conoce, la región es 'Sin región'.
    columns:
      - name: mes
        description: Primer día del mes del pedido (date).
      - name: region
      - name: pedidos
        description: Número de pedidos.
      - name: ventas
        description: Suma de total de los pedidos, en pesos.
""")
