import os, json, datetime as dt
import numpy as np, pandas as pd, duckdb
rng = np.random.default_rng(909)
os.makedirs("semantic", exist_ok=True)
tiendas = ["Chapinero", "Usaquén", "Kennedy", "Suba", "Envigado", "Laureles", "Granada Cali", "Cabecera"]
rows = []
d = dt.date(2024, 1, 1)
while d <= dt.date(2025, 12, 31):
    for t in tiendas:
        for _ in range(rng.poisson(14)):
            base = int(rng.integers(10, 900)) * 1000
            exento = rng.random() < 0.15
            sign = -1 if rng.random() < 0.03 else 1
            rows.append((d, t, "tienda", sign * base, 0 if exento else sign * round(base * 0.19)))
    if d >= dt.date(2025, 4, 1):
        for _ in range(rng.poisson(9)):
            base = int(rng.integers(20, 600)) * 1000
            rows.append((d, "Tienda online", "web", base, round(base * 0.19)))
    d += dt.timedelta(days=1)
df = pd.DataFrame(rows, columns=["fecha", "tienda", "canal", "base", "iva"])
df["fecha"] = pd.to_datetime(df.fecha)
df = df.sample(frac=1, random_state=1).sort_values("fecha", kind="stable").reset_index(drop=True)
CUT_NEW, CUT_OLD = pd.Timestamp("2025-04-01"), pd.Timestamp("2025-06-30")
leg = df[(df.fecha <= CUT_OLD) & (df.canal == "tienda")].copy()
leg["id"] = np.arange(500001, 500001 + len(leg))
new = df[df.fecha >= CUT_NEW].copy()
new = new.join(leg["id"].rename("id_legacy"))
new["id"] = [f"V2-{i:07d}" for i in range(1, len(new) + 1)]
new["valor"] = new.base + new.iva
con = duckdb.connect("bodega.duckdb")
con.execute("create table ventas_legacy as select id, fecha::date as fecha, tienda, base::bigint as valor_neto from leg order by id")
con.execute("create table ventas as select id, id_legacy::bigint as id_legacy, fecha::date as fecha, tienda, canal, valor::bigint as valor, iva::bigint as iva from new order by id")
con.execute("create table tiendas as select * from (values " + ",".join(f"('{t}', '{c}')" for t, c in zip(tiendas + ["Tienda online"], ["Bogotá"] * 4 + ["Medellín"] * 2 + ["Cali", "Bucaramanga", "Bogotá"])) + ") t(tienda, ciudad)")
con.execute("comment on table ventas_legacy is 'Ventas del POS anterior (Retail Pro). Sin cargas nuevas desde el 1 de julio de 2025.'")
con.execute("comment on table ventas is 'Ventas de la plataforma nueva (Odoo), desde el 1 de abril de 2025. Incluye canal web.'")
con.close()
open("semantic/metricas.yml", "w").write("""# Capa semántica del área de BI. Fuente única de verdad para las métricas del negocio.
version: 3
actualizado: 2024-02-14
responsable: equipo BI
metricas:
  ventas_netas:
    descripcion: Ventas sin IVA, netas de devoluciones.
    tabla: ventas_legacy
    expresion: SUM(valor_neto)
    dimension_tiempo: fecha
  numero_transacciones:
    descripcion: Número de transacciones (incluye devoluciones).
    tabla: ventas_legacy
    expresion: COUNT(*)
    dimension_tiempo: fecha
  ticket_promedio:
    descripcion: ventas_netas / numero_transacciones
dimensiones:
  tienda:
    tabla: tiendas
    llave: tienda
""")
if os.environ.get("TRUTH_OUT"):
    x = df[df.fecha.dt.year == 2025]
    json.dump({f"Q{q}": int(v) for q, v in x.groupby(x.fecha.dt.quarter).base.sum().items()}, open(os.environ["TRUTH_OUT"], "w"))
