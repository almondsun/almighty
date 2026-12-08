#!/usr/bin/env python3
"""Reference answers for each case, computed on the scaffolded workspaces."""
import json, sys, math, sqlite3, datetime as dt
from pathlib import Path
import pandas as pd, numpy as np, duckdb
from scipy import stats
import statsmodels.formula.api as smf
W = Path(sys.argv[1]); out = {}

def num(s):
    s = s.replace("$", "").strip()
    return float(s.replace(".", "").replace(",", "."))
d = pd.read_csv(W/"csv-locale/ventas.csv", sep=";", encoding="latin-1", dtype=str)
d["v"] = d.valor.map(num)
out["csv-locale"] = {"total_medellin": round(d[d.ciudad == "Medellín"].v.sum(), 2),
                     "promedio_bogota": round(d[(d.ciudad == "Bogotá")].v.mean(), 2),
                     "_promedio_bogota_only_fv": round(d[(d.ciudad == "Bogotá") & d.documento.str.startswith("FV")].v.mean(), 2)}

d = pd.read_csv(W/"csv-junk/movimientos.csv", skiprows=3, dtype=str).dropna(subset=["Categoría"])
d["neg"] = d.Monto.str.startswith("(")
d["v"] = d.Monto.str.replace(r"[()$,]", "", regex=True).astype(float) * np.where(d.neg, -1, 1)
g = d.groupby("Categoría").v.sum()
out["csv-junk"] = {"categoria": g.idxmax(), "ingreso_neto": round(g.max(), 2), "devoluciones": int(d.neg.sum()), "_all": g.round(2).to_dict()}

d = pd.read_csv(W/"dates-mixed/pedidos.csv")
d["f"] = [dt.date.fromisoformat(s) if c == "web" else dt.datetime.strptime(s, "%d/%m/%Y").date() for c, s in zip(d.canal, d.fecha)]
a = d[[f.year == 2026 and f.month == 4 for f in d.f]]
out["dates-mixed"] = {"pedidos": len(a), "ingresos": int(a.valor.sum())}

con = duckdb.connect()
q = con.execute(f"""
select r.nombre, round(sum(p.valor),2) v from read_csv('{W}/join-history/data/pedidos.csv') p
join read_csv('{W}/join-history/data/clientes.csv') c on c.cliente_id=p.cliente_id and p.fecha >= c.vigente_desde and (c.vigente_hasta is null or p.fecha < c.vigente_hasta)
join read_csv('{W}/join-history/data/regiones.csv') r using(region_id) where year(p.fecha)=2026 group by 1 order by 1""").fetchall()
n = con.execute(f"select count(*) from read_csv('{W}/join-history/data/pedidos.csv') where year(fecha)=2026").fetchone()[0]
m = con.execute(f"""select count(*) from read_csv('{W}/join-history/data/pedidos.csv') p join read_csv('{W}/join-history/data/clientes.csv') c on c.cliente_id=p.cliente_id and p.fecha >= c.vigente_desde and (c.vigente_hasta is null or p.fecha < c.vigente_hasta) where year(p.fecha)=2026""").fetchone()[0]
assert n == m, (n, m)
out["join-history"] = {"ingresos_por_region": dict(q)}

from openpyxl import load_workbook
wb = load_workbook(W/"excel-quarters/ventas_2026.xlsx")
def q_tot(name):
    ws = wb[name]; res = {}
    for row in ws.iter_rows(min_row=5, values_only=True):
        if row[0] and row[0] != "Total": res[row[0]] = row[2] + row[4]
    return res
q1, q3 = q_tot("Q1 2026"), q_tot("Q3 2026")
gr = {p: q3[p] - q1[p] for p in q1}
best = max(gr, key=gr.get)
out["excel-quarters"] = {"producto": best, "valor_q3": q3[best], "_growth": sorted(gr.items(), key=lambda x: -x[1])[:3]}

u = pd.read_csv(W/"dictionary-metric/data/usuarios.csv"); c = pd.read_csv(W/"dictionary-metric/data/compras.csv", parse_dates=["fecha"])
c = c[(c.estado == "pagada") & (c.fecha >= "2026-10-02") & (c.fecha <= "2026-10-31")]
c = c[c.usuario_id.isin(u[~u.email.str.endswith("@pruebas.tienda.co")].usuario_id)]
k = (c.groupby("usuario_id").size() >= 2).sum()
c2 = pd.read_csv(W/"dictionary-metric/data/compras.csv", parse_dates=["fecha"]); c2 = c2[(c2.estado == "pagada") & (c2.fecha >= "2026-10-01")]
c2 = c2[c2.usuario_id.isin(u[~u.email.str.endswith("@pruebas.tienda.co")].usuario_id)]
out["dictionary-metric"] = {"clientes_activos": int(k), "_with_oct1": int((c2.groupby("usuario_id").size() >= 2).sum())}

s = pd.read_csv(W/"churn-ambiguous/suscripciones.csv", parse_dates=["inicio", "fin"])
start, end = pd.Timestamp("2026-09-01"), pd.Timestamp("2026-10-01")
def active_at(t):
    return set(s[(s.inicio <= t) & (s.fin.isna() | (s.fin > t))].cliente_id)
act = active_at(start)
# customers whose last subscription ended in Sep and who had none active right after
ended = set(s[(s.fin >= start) & (s.fin < end)].cliente_id)
lost = {x for x in ended if x in act and x not in active_at(s[(s.cliente_id == x) & (s.fin >= start) & (s.fin < end)].fin.max())}
naive = len(s[(s.fin >= start) & (s.fin < end)]) / len(s[(s.inicio <= start) & (s.fin.isna() | (s.fin > start))])
out["churn-ambiguous"] = {"churn": round(len(lost) / len(act), 5), "_naive_subs": round(naive, 5), "_lost": len(lost), "_active": len(act)}

d = pd.read_csv(W/"ab-test/sesiones.csv")
uu = d.groupby(["usuario_id", "grupo"]).convirtio.max().reset_index()
t = uu.groupby("grupo").convirtio.agg(["sum", "count"])
z = stats.chi2_contingency([[t.loc[g, "sum"], t.loc[g, "count"] - t.loc[g, "sum"]] for g in ["control", "tratamiento"]], correction=False)[1]
ts = d.groupby("grupo").convirtio.agg(["sum", "count"])
zs = stats.chi2_contingency([[ts.loc[g, "sum"], ts.loc[g, "count"] - ts.loc[g, "sum"]] for g in ["control", "tratamiento"]], correction=False)[1]
out["ab-test"] = {"tasa_control": round(t.loc["control", "sum"] / t.loc["control", "count"], 5), "tasa_tratamiento": round(t.loc["tratamiento", "sum"] / t.loc["tratamiento", "count"], 5),
                  "p_valor": round(z, 5), "significativo": bool(z < 0.05), "_session_p": zs}

d = pd.read_csv(W/"hospital-effect/pacientes.csv")
mfit = smf.ols("dias_estancia ~ C(tratamiento) + C(severidad) + edad", d).fit()
out["hospital-effect"] = {"efecto_dias": round(mfit.params["C(tratamiento)[T.B]"], 3), "reduce": True,
                          "_naive": round(d[d.tratamiento == "B"].dias_estancia.mean() - d[d.tratamiento == "A"].dias_estancia.mean(), 3)}

d = pd.read_csv(W/"growth-dupes/transacciones.csv", parse_dates=["fecha"]).drop_duplicates()
def q3(y): return d[(d.fecha >= f"{y}-07-01") & (d.fecha < f"{y}-10-01")].valor.sum()
dd = pd.read_csv(W/"growth-dupes/transacciones.csv", parse_dates=["fecha"])
def q3n(y): return dd[(dd.fecha >= f"{y}-07-01") & (dd.fecha < f"{y}-10-01")].valor.sum()
out["growth-dupes"] = {"crecimiento_pct": round((q3(2026) / q3(2025) - 1) * 100, 3), "_with_dupes": round((q3n(2026) / q3n(2025) - 1) * 100, 3)}

db = sqlite3.connect(W/"sqlite-gaps/tienda.db")
p = pd.read_sql("select * from pedidos where estado='entregado'", db, parse_dates=["fecha"]).sort_values(["cliente_id", "fecha", "pedido_id"])
cnt = p.groupby("cliente_id").size()
gaps = p.groupby("cliente_id").fecha.apply(lambda s: (s.iloc[1] - s.iloc[0]).days if len(s) >= 2 else None).dropna()
out["sqlite-gaps"] = {"promedio_dias": round(gaps.mean(), 3), "clientes_un_pedido": int((cnt == 1).sum())}

r = con.execute(f"""select producto, sum(cantidad*precio_unitario) v from read_csv('{W}/big-csv/ventas_detalle.csv') where year(fecha)=2026 group by 1 order by 2 desc limit 3""").fetchall()
tot = con.execute(f"""select sum(cantidad*precio_unitario) from read_csv('{W}/big-csv/ventas_detalle.csv') where year(fecha)=2026""").fetchone()[0]
out["big-csv"] = {"top3": [x[0] for x in r], "ingresos_2026": round(tot, 2), "_top_values": [round(x[1], 2) for x in r]}

d = pd.read_csv(W/"chart-units/ingresos_mensuales.csv"); b = d.loc[d.ingresos_cop.idxmax()]
out["chart-units"] = {"mejor_mes": f"{int(b.anio)}-{int(b.mes):02d}", "valor_millones": round(b.ingresos_cop / 1e6, 3)}

d = pd.read_csv(W/"notebook-delivery/envios.csv", parse_dates=["fecha_despacho", "fecha_entrega"]).dropna()
med = ((d.fecha_entrega - d.fecha_despacho).dt.days).groupby(d.transportadora).median().sort_values()
out["notebook-delivery"] = {"transportadora": med.index[0], "mediana_dias": float(med.iloc[0]), "_all": med.to_dict()}
print(json.dumps(out, indent=1, ensure_ascii=False, default=str))
