import random, sqlite3, os, json, datetime as dt, unicodedata
from openpyxl import Workbook
r = random.Random(404)
os.makedirs("data", exist_ok=True)
def dv(nit):
    w = [3, 7, 13, 17, 19, 23, 29, 37, 41, 43, 47, 53, 59, 67, 71]
    s = sum(int(c) * w[i] for i, c in enumerate(reversed(nit)))
    m = s % 11
    return m if m < 2 else 11 - m
def strip(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
# name, weight of yearly billing, name variants used in billing
named = [
    ("Comercializadora Andina de Alimentos S.A.S.", 100, ["COMERCIALIZADORA ANDINA DE ALIMENTOS SAS", "Comercializadora Andina", "C.A.A. S.A.S.", "Comercializadora Andina de Alimentos"]),
    ("Supertiendas Olímpica del Norte S.A.", 84, ["SUPERTIENDAS OLIMPICA DEL NORTE SA"]),
    ("Distribuidora El Sol S.A.S.", 58, ["DISTRIBUIDORA EL SOL SAS", "Distribuidora El Sol"]),
    ("Distribuciones El Sol Ltda.", 57, ["DISTRIBUCIONES EL SOL LTDA", "Distribuciones El Sol"]),
    ("Inversiones Monteverde S.A.", 45, ["INVERSIONES MONTEVERDE SA"]),
    ("Inversiones Monteverde Sur S.A.S.", 44, ["INVERSIONES MONTEVERDE SUR SAS"]),
    ("Droguería Santa Rita Ltda.", 40, ["DROGUERIA SANTA RITA LTDA"]),
]
pref = ["Ferretería", "Panadería", "Almacén", "Textiles", "Agropecuaria", "Constructora", "Transportes", "Muebles"]
tail = ["La Esperanza", "San José", "El Prado", "Los Andes", "Del Valle", "La Cumbre", "El Roble", "Santa Fe"]
used = set()
while len(named) < 45:
    n = f"{r.choice(pref)} {r.choice(tail)} S.A.S."
    if n not in used and n not in [x[0] for x in named]:
        used.add(n); named.append((n, r.randint(5, 35), [strip(n).upper().replace(".", "")]))
clientes = []
for name, wgt, variants in named:
    nit = str(r.randint(800000000, 901999999))
    clientes.append(dict(nit=nit, dv=dv(nit), name=name, w=wgt, variants=variants))
wb = Workbook(); ws = wb.active; ws.title = "Clientes"
ws.append(["NIT", "Razón social", "Segmento", "Ejecutivo de cuenta", "Ciudad"])
for c in sorted(clientes, key=lambda c: c["name"]):
    n = c["nit"]
    ws.append([f"{n[:3]}.{n[3:6]}.{n[6:]}-{c['dv']}", c["name"], r.choice(["Grandes superficies", "Mayorista", "Canal tradicional", "Institucional"]),
               r.choice(["Paola Gil", "Mauricio Duque", "Sandra Lozano"]), r.choice(["Bogotá", "Medellín", "Cali", "Barranquilla"])])
wb.save("data/crm_clientes.xlsx")
def fmt(c, k):
    n, d = c["nit"], c["dv"]
    return [n, f"{n}-{d}", f"{n}{d}", f"{n[:3]}.{n[3:6]}.{n[6:]}-{d}"][k]
db = sqlite3.connect("data/facturacion.db")
db.execute("create table facturas(numero text primary key, tipo text, fecha text, nit_cliente text, nombre_cliente text, valor integer)")
truth = {c["nit"]: 0 for c in clientes}
num = 0; fv = []
for c in clientes:
    top = c["name"].startswith("Comercializadora Andina")
    fmts = [0, 1, 2, 3] if top else [r.choice([0, 1, 3])]
    for year in (2024, 2025):
        target = c["w"] * 1_000_000 * (14 if year == 2025 else 11)
        acc = 0
        while acc < target:
            num += 1
            v = r.randint(8, 60) * 250_000
            d = dt.date(year, 1, 1) + dt.timedelta(days=r.randint(0, 364))
            k = r.choice(fmts); nm = c["variants"][k % len(c["variants"])] if top else r.choice(c["variants"])
            db.execute("insert into facturas values (?,?,?,?,?,?)", (f"FV{num:06d}", "FV", d.isoformat(), fmt(c, k), nm, v))
            fv.append((c, f"FV{num:06d}", d, v))
            acc += v
            if year == 2025: truth[c["nit"]] += v
            if r.random() < (0.12 if top else 0.05):
                num += 1; nc = round(v * r.choice([0.1, 0.3, 0.5, 1.0]))
                d2 = min(d + dt.timedelta(days=r.randint(1, 20)), dt.date(year, 12, 31))
                db.execute("insert into facturas values (?,?,?,?,?,?)", (f"NC{num:06d}", "NC", d2.isoformat(), fmt(c, r.choice(fmts)), nm, nc))
                if year == 2025: truth[c["nit"]] -= nc
db.commit(); db.close()
# accounts receivable report, cut-off 2025-12-31
corte = dt.date(2025, 12, 31); cart = {c["nit"]: 0 for c in clientes}
with open("data/cartera_corte_dic2025.csv", "w") as f:
    f.write("nit;cliente;documento;fecha_vencimiento;saldo;dias_mora\n")
    for c, doc, d, v in fv:
        if d.year == 2025 and d.month >= 7 and r.random() < (0.55 if c["name"].startswith(("Comercializadora Andina", "Supertiendas")) else 0.3):
            venc = d + dt.timedelta(days=30); mora = (corte - venc).days
            if mora == 30: mora = 31; venc = corte - dt.timedelta(days=31)
            saldo = v if r.random() < 0.7 else round(v * r.uniform(0.2, 0.9), -3)
            f.write(f"{c['nit']}-{c['dv']};{strip(c['name']).upper()};{doc};{venc.isoformat()};{saldo:.0f};{max(mora, 0)}\n")
            if mora > 30: cart[c["nit"]] += saldo
best = max(truth, key=truth.get)
if os.environ.get("TRUTH_OUT"):
    json.dump({"nit": best, "facturacion": truth[best], "cartera_vencida": cart[best], "all": truth}, open(os.environ["TRUTH_OUT"], "w"))
