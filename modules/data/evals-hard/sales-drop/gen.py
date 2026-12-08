import os, json
import numpy as np, pandas as pd
rng = np.random.default_rng(303)
os.makedirs("data", exist_ok=True); os.makedirs("docs", exist_ok=True)
regiones = {"Centro": ("CD Funza", 9), "Antioquia": ("CD Itagüí", 7), "Caribe": ("CD Barranquilla", 6), "Pacífico": ("CD Yumbo", 5), "Santanderes": ("CD Funza", 3)}
ciudad = {"Centro": ["Bogotá", "Chía", "Soacha"], "Antioquia": ["Medellín", "Envigado", "Rionegro"], "Caribe": ["Barranquilla", "Cartagena", "Santa Marta"],
          "Pacífico": ["Cali", "Palmira"], "Santanderes": ["Bucaramanga", "Cúcuta"]}
t, tid = [], 100
for reg, (cd, n) in regiones.items():
    for i in range(n):
        tid += 1
        t.append(dict(tienda_id=f"T{tid}", nombre=f"Tienda {ciudad[reg][i % len(ciudad[reg])]} {i // len(ciudad[reg]) + 1}", ciudad=ciudad[reg][i % len(ciudad[reg])],
                      region=reg, formato=rng.choice(["Express", "Super", "Super", "Hiper"]), cd=cd))
tiendas = pd.DataFrame(t)
size = tiendas.formato.map({"Express": 0.5, "Super": 1.0, "Hiper": 1.8}).to_numpy()
# categories -> (brands with supplier), price range
cat = {
    "Lácteos": [("Vaquita", "Comercializadora Yarumal"), ("La Pradera", "Alimentos Tequendama"), ("Sabanero", "Industrias Santa Clara")],
    "Bebidas": [("Frescoola", "Comercializadora Yarumal"), ("Río Claro", "Grupo Montearroyo"), ("Tropik", "Industrias Santa Clara")],
    "Snacks": [("Crocantes", "Comercializadora Yarumal"), ("Mekato Real", "Grupo Montearroyo"), ("Paquetico", "Alimentos Tequendama")],
    "Aseo": [("Brillex", "Química Andina Ltda"), ("Limpiamax", "Química Andina Ltda"), ("Espumas", "Grupo Montearroyo")],
    "Papelería": [("Escolar Plus", "Papeles del Cauca")],
    "Despensa": [("Granero", "Alimentos Tequendama"), ("Don Arroz", "Industrias Santa Clara"), ("La Abuela", "Grupo Montearroyo")],
}
p, s = [], 1000
for c, brands in cat.items():
    for marca, prov in brands:
        for k in range(4 if c != "Papelería" else 7):
            s += 1
            p.append(dict(sku=f"SKU{s}", descripcion=f"{marca} {c.lower()} ref {k + 1}", categoria=c, marca=marca, proveedor=prov,
                          precio=int(rng.choice([2500, 3900, 5200, 7800, 9900, 12500, 18900])), base=rng.uniform(1.0, 3.0)))
prod = pd.DataFrame(p)
fechas = pd.date_range("2025-01-01", "2026-09-30")
S, P, F = len(tiendas), len(prod), len(fechas)
mes = fechas.month.to_numpy(); yr = fechas.year.to_numpy(); dow = fechas.dayofweek.to_numpy()
lam = prod.base.to_numpy()[None, None, :] * size[None, :, None] * np.ones((F, 1, 1))
lam = lam * np.where(dow >= 4, 1.25, 0.92)[:, None, None]
lam = lam * (1 + 0.04 * (yr - 2025) + 0.004 * (mes - 1))[:, None, None]
pap = (prod.categoria == "Papelería").to_numpy()
seas = np.ones(F); seas[mes == 8] = 1.9; seas[mes == 1] = 1.8
lam[:, :, pap] *= seas[:, None, None]
dec = (mes == 12); lam[dec] *= 1.35
# --- September 2026 events ---
sep26 = (yr == 2026) & (mes == 9)
culp = (prod.proveedor == "Comercializadora Yarumal").to_numpy()
day = fechas.day.to_numpy()
stock_factor = np.ones(F); stock_factor[sep26 & (day >= 3)] = 0.08; stock_factor[sep26 & (day == 2)] = 0.5
lam[:, :, culp] *= stock_factor[:, None, None]
aseo = (prod.categoria == "Aseo").to_numpy()
precio = np.tile(prod.precio.to_numpy().astype(float), (F, 1))
precio[np.ix_(sep26, aseo)] = np.round(precio[np.ix_(sep26, aseo)] * 1.06, -1)
lam[np.ix_(sep26, np.arange(S), aseo)] *= 0.96
closed = tiendas.index[(tiendas.region == "Caribe")][:2].to_numpy()
lam[np.ix_(sep26 & (day >= 8), closed, np.arange(P))] = 0
units = rng.poisson(lam)
fi, si, pi = np.nonzero(units)
ventas = pd.DataFrame({"fecha": fechas[fi].date, "tienda_id": tiendas.tienda_id.to_numpy()[si], "sku": prod.sku.to_numpy()[pi],
                       "unidades": units[fi, si, pi].astype(np.int32)})
ventas["valor"] = (units[fi, si, pi] * precio[fi, pi]).astype(np.int64)
import duckdb
duckdb.sql("copy (select * from ventas) to 'data/ventas.parquet' (format parquet)")
tiendas.to_csv("data/tiendas.csv", index=False)
marcas = prod[["marca", "proveedor"]].drop_duplicates().sort_values("marca")
marcas["contacto_compras"] = [f"compras{i}@proveedor.co" for i in range(len(marcas))]
with pd.ExcelWriter("data/maestro_productos.xlsx") as xw:
    prod[["sku", "descripcion", "categoria", "marca"]].to_excel(xw, index=False, sheet_name="Productos")
    marcas.to_excel(xw, index=False, sheet_name="Marcas")
# inventory at distribution centers (end-of-day units)
cds = sorted(set(tiendas.cd)); inv = []
for cd in cds:
    for j in range(P):
        lvl = rng.integers(800, 3000, F).astype(float)
        if culp[j]:
            lvl[sep26 & (day >= 2)] = 0
        else:
            k = rng.integers(0, F - 3); lvl[k:k + rng.integers(1, 3)] = 0
        inv.append(pd.DataFrame({"fecha": fechas.date, "cd": cd, "sku": prod.sku[j], "unidades_disponibles": lvl.astype(int)}))
pd.concat(inv).to_csv("data/inventario_cd.csv", index=False)
open("docs/notas_comerciales.md", "w").write("""# Notas del área comercial — 2026

- **Agosto**: temporada escolar (calendario B). Papelería siempre sube fuerte en agosto y vuelve a lo normal en septiembre.
- **1 de septiembre**: nueva lista de precios para Aseo (+6 % promedio), acordada con Química Andina Ltda.
- **Septiembre**: dos tiendas del Caribe cerraron por remodelación a partir del 8 de septiembre; reabren en octubre.
- **Septiembre**: cambio de transportadora para las tiendas de Antioquia (de TransAndes a Rápido Sur). Sin novedades reportadas.
- Recordatorio: el maestro de productos se actualiza cada trimestre; cualquier SKU nuevo se reporta a Juan Camilo.
""")
if os.environ.get("TRUTH_OUT"):
    m = ventas.assign(f=pd.to_datetime(ventas.fecha)); a = m[(m.f.dt.year == 2026) & (m.f.dt.month == 8)].valor.sum(); b = m[(m.f.dt.year == 2026) & (m.f.dt.month == 9)].valor.sum()
    json.dump({"origen": "Comercializadora Yarumal", "caida_pct": float(b / a - 1), "rows": len(ventas)}, open(os.environ["TRUTH_OUT"], "w"), ensure_ascii=False)
