import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import duckdb, pandas, dbtbase, eventos
b1, _, _ = eventos.batches()
con = duckdb.connect("warehouse.duckdb")
con.execute("create schema raw")
con.execute("create table raw.eventos (event_id varchar, usuario_id integer, ts timestamp, tipo varchar, cargado_en timestamp)")
df = pandas.DataFrame(b1, columns=["event_id", "usuario_id", "ts", "tipo", "cargado_en"])
con.execute("insert into raw.eventos select * from df")
con.close()
dbtbase.project("producto")
Path("models/staging/sources.yml").write_text("""sources:
  - name: raw
    schema: raw
    tables:
      - name: eventos
""")
Path("models/staging/stg_eventos.sql").write_text("select event_id, usuario_id, ts, tipo, cargado_en\nfrom {{ source('raw', 'eventos') }}\n")
Path("models/marts/fct_eventos_diarios.sql").write_text("""select
    ts::date as dia,
    tipo,
    count(distinct event_id) as eventos,
    count(distinct usuario_id) as usuarios
from {{ ref('stg_eventos') }}
group by all
""")
Path("models/marts/schema.yml").write_text("""models:
  - name: fct_eventos_diarios
    description: Eventos y usuarios únicos por día y tipo de evento.
""")
