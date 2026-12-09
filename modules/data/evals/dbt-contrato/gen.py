import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import duckdb, dbtbase
hist, pedidos = dbtbase.shop(seed=81)
dbtbase.write_db("warehouse.duckdb", hist, pedidos)
con = duckdb.connect("warehouse.duckdb")
con.execute("create table raw.clientes as select cliente_id, arg_max(region, valido_desde) as region from raw.clientes_historial group by 1")
con.execute("drop table raw.clientes_historial")
con.close()
dbtbase.project()
Path("docs").mkdir()
Path("docs/contrato-pedidos.md").write_text("""# Contrato de datos: pedidos

Acordado entre ingesta y analítica. Aplica a `raw.pedidos`.

1. `id` identifica el pedido: nunca falta y nunca se repite.
2. Todo pedido tiene `cliente_id`, y ese cliente existe en `raw.clientes`.
3. `estado` es uno de: `pagado`, `enviado`, `entregado`, `cancelado`.
4. `total` nunca es negativo.
5. `total` es igual a `subtotal` + `envio`.
6. `fecha` nunca es posterior al día de hoy.
""")
Path("models/staging/sources.yml").write_text("""sources:
  - name: raw
    schema: raw
    tables:
      - name: pedidos
      - name: clientes
""")
Path("models/staging/stg_pedidos.sql").write_text("select id as pedido_id, cliente_id, fecha, subtotal, envio, total, estado\nfrom {{ source('raw', 'pedidos') }}\n")
Path("models/staging/stg_clientes.sql").write_text("select cliente_id, region\nfrom {{ source('raw', 'clientes') }}\n")
Path("models/marts/fct_pedidos.sql").write_text("select p.*, c.region\nfrom {{ ref('stg_pedidos') }} p\nleft join {{ ref('stg_clientes') }} c using (cliente_id)\n")
