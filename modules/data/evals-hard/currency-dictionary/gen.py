import random, sqlite3, os, json, datetime as dt
r = random.Random(101)
os.makedirs("data", exist_ok=True); os.makedirs("docs", exist_ok=True)
D0, D1, CUT = dt.date(2024, 7, 1), dt.date(2025, 12, 31), dt.date(2025, 7, 1)
days = [D0 + dt.timedelta(d) for d in range((D1 - D0).days + 1)]
biz = [d for d in days if d.weekday() < 5]
trm, x = {}, 4050.0
for d in biz:
    x *= 1 + r.gauss(0.00025, 0.005)
    trm[d] = round(x, 2)
with open("data/trm.csv", "w") as f:
    f.write("fecha;trm\n")
    for d in biz:
        f.write(f"{d.isoformat()};{trm[d]:,.2f}\n".replace(",", "X").replace(".", ",").replace("X", "."))
lineas = {"Licencias": (1500, 14000), "Soporte": (300, 2500), "Implementación": (2500, 22000), "Capacitación": (200, 1800)}
ciudades = ["Bogotá", "Medellín", "Cali", "Barranquilla", "Bucaramanga", "Pereira"]
db = sqlite3.connect("data/facturacion.db")
db.executescript("""
create table clientes(cliente_id integer primary key, nombre text, ciudad text);
create table facturas(numero text primary key, fecha text, cliente_id integer, linea text, valor real, estado text);
create table eventos_documento(id integer primary key, numero text, evento text, fecha text, usuario text);
""")
for c in range(1, 81):
    db.execute("insert into clientes values (?,?,?)", (c, f"Cliente {c:03d} S.A.S.", r.choice(ciudades)))
truth = {"total_usd": 0.0, "por_linea": {k: 0.0 for k in lineas}}
old_n, new_n, nc_n, emitted = 10000, 0, 0, []
for d in biz:
    for _ in range(r.choice([3, 4, 4, 5, 6])):
        linea = r.choices(list(lineas), [3, 5, 2, 2])[0]
        usd = round(r.uniform(*lineas[linea]), 2)
        anulada = r.random() < 0.06
        if d < CUT:
            old_n += 1
            db.execute("insert into facturas values (?,?,?,?,?,?)", (str(old_n), d.isoformat(), r.randint(1, 80), linea, usd, "A" if anulada else "V"))
        else:
            new_n += 1; num = f"FE-{new_n:06d}"
            db.execute("insert into facturas values (?,?,?,?,?,?)", (num, d.isoformat(), r.randint(1, 80), linea, round(usd * trm[d]), None))
            db.execute("insert into eventos_documento(numero,evento,fecha,usuario) values (?,?,?,?)", (num, "EMISION", d.isoformat(), "sigo"))
            if anulada:
                later = d + dt.timedelta(days=r.randint(0, 6))
                db.execute("insert into eventos_documento(numero,evento,fecha,usuario) values (?,?,?,?)", (num, "ANULACION", later.isoformat(), r.choice(["mgomez", "jrestrepo", "lcastro"])))
            if not anulada:
                emitted.append((linea, usd))
        if d.year == 2025 and not anulada:
            truth["total_usd"] += usd; truth["por_linea"][linea] += usd
    if d >= CUT and len(emitted) > 20 and r.random() < 0.45:
        linea, usd0 = emitted[r.randrange(len(emitted) - 20, len(emitted))]
        cop = round(usd0 * r.choice([0.1, 0.25, 0.5, 1.0]) * trm[d])
        nc_n += 1; num = f"NC-{nc_n:06d}"
        db.execute("insert into facturas values (?,?,?,?,?,?)", (num, d.isoformat(), r.randint(1, 80), linea, cop, None))
        db.execute("insert into eventos_documento(numero,evento,fecha,usuario) values (?,?,?,?)", (num, "EMISION", d.isoformat(), "sigo"))
        truth["total_usd"] -= cop / trm[d]; truth["por_linea"][linea] -= cop / trm[d]
db.commit(); db.close()
open("docs/diccionario_datos.md", "w").write("""# Diccionario de datos — facturación

Última actualización: marzo de 2024 (equipo de BI).

## facturas
| columna | descripción |
|---|---|
| numero | número consecutivo de la factura |
| fecha | fecha de emisión (AAAA-MM-DD) |
| cliente_id | cliente (ver tabla clientes) |
| linea | línea de negocio |
| valor | valor de la factura en dólares (USD), antes de impuestos |
| estado | V = vigente, A = anulada |

## clientes
| columna | descripción |
|---|---|
| cliente_id | identificador |
| nombre | razón social |
| ciudad | ciudad principal |

## Otras fuentes
- trm.csv: tasa representativa del mercado (COP por USD) por día hábil, publicada por el Banco de la República.
""")
open("docs/CHANGELOG.md", "w").write("""# Cambios en sistemas

- 2025-09-15: nuevo tablero de cartera en Power BI.
- 2025-07-01: salida en vivo de SIGO ERP para facturación electrónica. Los documentos se emiten en pesos colombianos.
- 2025-02-10: se agregan las ciudades de Pereira y Bucaramanga al maestro de clientes.
- 2024-11-03: migración del servidor de reportes.
""")
if os.environ.get("TRUTH_OUT"):
    json.dump(truth, open(os.environ["TRUTH_OUT"], "w"), ensure_ascii=False)
