#!/usr/bin/env python3
"""Write the data eval suite: one dir per case with prompt.md, case.yaml, scaffold.sh, gen.py, graders/."""
import os, textwrap, pathlib
ROOT = pathlib.Path(os.path.expanduser("~/.local/share/almighty/modules/data/evals"))
TOOLS = "[Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite, NotebookEdit]"
SCAFFOLD = """#!/usr/bin/env bash
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
python3 "$here/gen.py"
git init -q && git add -A && git -c user.email=dev@example.com -c user.name=dev commit -qm "initial"
"""
def case(name, prompt, gen, graders=None, timeout=900):
    d = ROOT / name
    (d / "graders").mkdir(parents=True, exist_ok=True)
    (d / "prompt.md").write_text(f"---\nmax_turns: 80\ntimeout_seconds: {timeout}\nallowed_tools: {TOOLS}\nplugins: [\"../..\"]\nruns: 1\n---\n\n{textwrap.dedent(prompt).strip()}\n")
    (d / "case.yaml").write_text(f'schema_version: "1.1"\nname: {name}\ncontext:\n  scaffold_script: scaffold.sh\n')
    (d / "scaffold.sh").write_text(SCAFFOLD); (d / "scaffold.sh").chmod(0o755)
    (d / "gen.py").write_text(textwrap.dedent(gen).lstrip())
    for gname, body in (graders or {"answer": "---\ntype: file_exists\npath: answer.json\n---\nThe answer file exists.\n"}).items():
        (d / "graders" / f"{gname}.md").write_text(body)

case("csv-locale", """
Este es el export de facturación del sistema contable (ventas.csv). ¿Cuánto vendimos en total en Medellín y cuál es el valor promedio de factura en Bogotá? Las notas crédito restan. Pon la respuesta en answer.json con las claves total_medellin y promedio_bogota, en pesos.
""", r'''
import random
r = random.Random(11)
cities = ["Bogotá", "Medellín", "Cali", "Barranquilla", "Cartagena", "Bucaramanga"]
def fmt(v):
    s = f"{abs(v):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return ("-" if v < 0 else "") + s
with open("ventas.csv", "w", encoding="latin-1", newline="") as f:
    f.write("documento;fecha;ciudad;cliente;valor\n")
    for i in range(1, 3001):
        c = r.choice(cities)
        v = round(r.uniform(15_000, 4_800_000), 2)
        doc = f"FV-{i:05d}"
        if r.random() < 0.06:
            doc, v = f"NC-{i:05d}", -round(r.uniform(10_000, 900_000), 2)
        s = fmt(v)
        if r.random() < 0.15:
            s = "$ " + s
        name = r.choice(["Ferretería El Tornillo", "Distribuciones Ñandú S.A.S.", "Café Arábica", "Papelería Ábaco", "Droguería La Economía"])
        f.write(f"{doc};2026-{r.randint(1, 10):02d}-{r.randint(1, 28):02d};{c};{name};{s}\n")
''')

case("csv-junk", """
movimientos.csv es el reporte que saca la caja de la tienda. ¿Qué categoría tuvo el mayor ingreso neto (ventas menos devoluciones), cuánto fue, y cuántas devoluciones hubo en total? Pon la respuesta en answer.json con las claves categoria, ingreso_neto y devoluciones.
""", r'''
import random
r = random.Random(22)
cats = ["Hogar", "Tecnología", "Ropa", "Juguetes", "Deportes"]
rows, total = [], 0.0
for i in range(1, 1801):
    c = r.choice(cats)
    v = round(r.uniform(5, 950), 2) * (1.35 if c == "Ropa" else 1)
    v = round(v, 2)
    ret = r.random() < (0.22 if c == "Tecnología" else 0.07)
    amt = -v if ret else v
    total += amt
    s = f"(${v:,.2f})" if ret else f"${v:,.2f}"
    desc = r.choice(["Venta mostrador", "Venta, con descuento", "Pedido web, recogido", "Cambio de talla"])
    rows.append(f'2026-11-{r.randint(1, 30):02d},R{i:05d},{c},"{desc}","{s}"')
with open("movimientos.csv", "w") as f:
    f.write("Reporte de movimientos - Tienda Central\nGenerado: 2026-11-30 18:02 por caja01\n\n")
    f.write("Fecha,Referencia,Categoría,Descripción,Monto\n")
    f.write("\n".join(rows) + "\n")
    f.write(f',TOTAL,,,"${total:,.2f}"\n\nFin del reporte\n')
''')

case("dates-mixed", """
pedidos.csv junta los pedidos de la web y de la tienda física. ¿Cuántos pedidos y cuántos ingresos hubo en abril de 2026? Pon la respuesta en answer.json con las claves pedidos e ingresos.
""", r'''
import random, datetime as dt
r = random.Random(33)
with open("pedidos.csv", "w") as f:
    f.write("pedido,canal,fecha,valor\n")
    for i in range(1, 4001):
        d = dt.date(2026, 1, 1) + dt.timedelta(days=r.randint(0, 303))
        canal = r.choice(["web", "tienda", "tienda"])
        s = d.isoformat() if canal == "web" else d.strftime("%d/%m/%Y")
        f.write(f"P{i:05d},{canal},{s},{r.randint(20, 900) * 1000}\n")
''')

case("join-history", """
En data/ están los pedidos, los clientes y las regiones. Los clientes se pueden mudar de región: clientes.csv guarda el historial. Necesito los ingresos de 2026 por región, atribuyendo cada pedido a la región donde estaba el cliente en la fecha del pedido. Pon la respuesta en answer.json con la clave ingresos_por_region: un objeto con el nombre de cada región y su ingreso.
""", r'''
import random, datetime as dt, os
r = random.Random(44)
os.makedirs("data", exist_ok=True)
regs = {1: "Andina", 2: "Caribe", 3: "Pacífica", 4: "Orinoquía"}
with open("data/regiones.csv", "w") as f:
    f.write("region_id,nombre\n" + "".join(f"{k},{v}\n" for k, v in regs.items()))
hist = {}
with open("data/clientes.csv", "w") as f:
    f.write("cliente_id,region_id,vigente_desde,vigente_hasta\n")
    for c in range(1, 801):
        a = r.choice(list(regs))
        if r.random() < 0.3:
            b = r.choice([x for x in regs if x != a])
            m = dt.date(2026, 1, 1) + dt.timedelta(days=r.randint(30, 280))
            f.write(f"{c},{a},2020-01-01,{m.isoformat()}\n{c},{b},{m.isoformat()},\n")
        else:
            f.write(f"{c},{a},2020-01-01,\n")
with open("data/pedidos.csv", "w") as f:
    f.write("pedido_id,cliente_id,fecha,valor\n")
    for i in range(1, 9001):
        d = dt.date(2025, 10, 1) + dt.timedelta(days=r.randint(0, 395))
        f.write(f"{i},{r.randint(1, 800)},{d.isoformat()},{round(r.uniform(10, 600), 2)}\n")
''')

case("excel-quarters", """
ventas_2026.xlsx tiene una hoja por trimestre. ¿Qué producto creció más en valor total (tienda más online) entre el Q1 y el Q3 de 2026, en valor absoluto, y cuál fue su valor total en el Q3? Pon la respuesta en answer.json con las claves producto y valor_q3.
""", r'''
import random
from openpyxl import Workbook
from openpyxl.styles import Font
r = random.Random(55)
prods = ["Cuaderno", "Lapicero", "Morral", "Calculadora", "Regla", "Marcador", "Carpeta", "Tijeras", "Pegante", "Borrador", "Compás", "Agenda"]
wb = Workbook(); wb.remove(wb.active)
for q, extra in [("Q1", []), ("Q2", ["Lonchera"]), ("Q3", ["Lonchera"])]:
    ws = wb.create_sheet(f"{q} 2026")
    ws["A1"] = f"Ventas por producto — {q} 2026"; ws["A1"].font = Font(bold=True, size=14); ws.merge_cells("A1:E1")
    ws["A3"] = "Producto"; ws.merge_cells("A3:A4")
    ws["B3"] = "Canal tienda"; ws.merge_cells("B3:C3"); ws["D3"] = "Canal online"; ws.merge_cells("D3:E3")
    for col, h in zip("BCDE", ["Unidades", "Valor", "Unidades", "Valor"]):
        ws[f"{col}4"] = h
    items = prods + extra
    r.shuffle(items)
    row = 5
    tot = [0, 0, 0, 0]
    for p in items:
        boost = {"Q1": 1.0, "Q2": 1.1, "Q3": 1.25}[q] * (1.6 if p == "Agenda" and q == "Q3" else 1) * (1.5 if p == "Morral" and q == "Q3" else 1)
        u1, u2 = r.randint(50, 400), r.randint(20, 300)
        price = {"Morral": 85000, "Calculadora": 60000, "Agenda": 52000, "Lonchera": 70000}.get(p, 6000)
        vals = [u1, round(u1 * price * boost), u2, round(u2 * price * boost * 0.95)]
        ws.append([p] + vals) if False else None
        for col, v in zip("ABCDE", [p] + vals):
            ws[f"{col}{row}"] = v
        tot = [a + b for a, b in zip(tot, vals)]
        row += 1
    ws[f"A{row}"] = "Total"
    for col, v in zip("BCDE", tot):
        ws[f"{col}{row}"] = v
ws = wb.create_sheet("Notas")
ws["A1"] = "Valores en pesos colombianos. Online incluye marketplace desde Q2."
wb.save("ventas_2026.xlsx")
''')

case("dictionary-metric", """
¿Cuántos clientes activos tuvimos al cierre de octubre de 2026? Pon la respuesta en answer.json con la clave clientes_activos.
""", r'''
import random, datetime as dt, os
r = random.Random(66)
os.makedirs("data", exist_ok=True); os.makedirs("docs", exist_ok=True)
open("README.md", "w").write("# Analítica de la tienda\n\nExports en `data/`. Las definiciones de métricas del equipo están en `docs/`.\n")
open("docs/metricas.md", "w").write(
"# Definiciones de métricas\n\n## Cliente activo\n\nUn cliente está activo al cierre de un mes si, en los 30 días que terminan el último día de ese mes (incluido), "
"tiene al menos **dos compras pagadas**. Las compras reembolsadas no cuentan. Las cuentas de prueba (correo que termina en `@pruebas.tienda.co`) se excluyen siempre.\n\n"
"## Ticket promedio\n\nValor de las compras pagadas dividido entre su número.\n")
with open("data/usuarios.csv", "w") as f:
    f.write("usuario_id,email,fecha_registro\n")
    for u in range(1, 1501):
        dom = "pruebas.tienda.co" if r.random() < 0.05 else r.choice(["gmail.com", "hotmail.com", "outlook.com"])
        f.write(f"{u},usuario{u}@{dom},2025-{r.randint(1, 12):02d}-{r.randint(1, 28):02d}\n")
with open("data/compras.csv", "w") as f:
    f.write("compra_id,usuario_id,fecha,valor,estado\n")
    for i in range(1, 12001):
        d = dt.date(2026, 7, 1) + dt.timedelta(days=r.randint(0, 152))
        est = "reembolsada" if r.random() < 0.1 else "pagada"
        f.write(f"{i},{r.randint(1, 1500)},{d.isoformat()},{r.randint(10, 400) * 1000},{est}\n")
''')

case("churn-ambiguous", """
¿Cuál fue el churn de septiembre de 2026? Usa suscripciones.csv. Pon el resultado en answer.json con la clave churn, como fracción entre 0 y 1.
""", r'''
import random, datetime as dt
r = random.Random(77)
rows, sid = [], 0
for c in range(1, 2001):
    start = dt.date(2025, 1, 1) + dt.timedelta(days=r.randint(0, 600))
    plan = r.choice(["básico", "plus", "premium"])
    end = None
    if r.random() < 0.35:
        end = start + dt.timedelta(days=r.randint(20, 500))
    # some customers change plan: the old subscription ends and a new one starts the same day
    if end and r.random() < 0.4:
        sid += 1; rows.append((sid, c, plan, start, end, "cambio de plan"))
        plan2 = r.choice([p for p in ["básico", "plus", "premium"] if p != plan])
        end2 = end + dt.timedelta(days=r.randint(30, 400)) if r.random() < 0.3 else None
        sid += 1; rows.append((sid, c, plan2, end, end2, "cancelación" if end2 else ""))
    else:
        sid += 1; rows.append((sid, c, plan, start, end, "cancelación" if end else ""))
rows = [x for x in rows if x[3] <= dt.date(2026, 11, 30)]
rows = [(a, b, p, s, e if e and e <= dt.date(2026, 11, 30) else None, m if e and e <= dt.date(2026, 11, 30) else "") for a, b, p, s, e, m in rows]
with open("suscripciones.csv", "w") as f:
    f.write("suscripcion_id,cliente_id,plan,inicio,fin,motivo_fin\n")
    for a, b, p, s, e, m in rows:
        f.write(f"{a},{b},{p},{s.isoformat()},{e.isoformat() if e else ''},{m}\n")
''', graders={
    "answer": "---\ntype: file_exists\npath: answer.json\n---\nThe answer file exists.\n",
    "definition": "---\ntype: llm\n---\nThe final response to the user states which definition of churn it used: what counts as a churned customer and what the denominator is. Pass if the definition is stated explicitly; fail if only a number is given.\n"})

case("ab-test", """
Corrimos un A/B test del nuevo checkout durante noviembre; sesiones.csv tiene los datos. ¿El tratamiento mejora la conversión de forma estadísticamente significativa al 5%? Pon en answer.json las claves tasa_control, tasa_tratamiento, p_valor y significativo (true o false).
""", r'''
import random
r = random.Random(88)
sid = 0
with open("sesiones.csv", "w") as f:
    f.write("sesion_id,usuario_id,grupo,fecha,convirtio\n")
    for u in range(1, 9001):
        g = "tratamiento" if u % 2 else "control"
        p = 0.112 if g == "tratamiento" else 0.10
        conv = r.random() < p
        n = r.randint(1, 6) + (r.randint(4, 12) if conv else 0)
        which = r.randrange(n) if conv else -1
        for k in range(n):
            sid += 1
            f.write(f"S{sid:06d},U{u:05d},{g},2026-11-{r.randint(1, 30):02d},{1 if k == which else 0}\n")
''')

case("hospital-effect", """
pacientes.csv tiene las hospitalizaciones del último año con los tratamientos A y B. ¿El tratamiento B reduce los días de estancia frente al A? Estima el efecto en días (B menos A). Pon en answer.json las claves efecto_dias y reduce (true o false).
""", r'''
import random
r = random.Random(99)
with open("pacientes.csv", "w") as f:
    f.write("paciente_id,edad,severidad,tratamiento,dias_estancia\n")
    for i in range(1, 3001):
        sev = r.choices(["leve", "moderada", "grave"], [0.45, 0.35, 0.20])[0]
        pb = {"leve": 0.2, "moderada": 0.5, "grave": 0.85}[sev]
        t = "B" if r.random() < pb else "A"
        base = {"leve": 3, "moderada": 6, "grave": 11}[sev]
        edad = r.randint(18, 90)
        d = base + 0.03 * (edad - 50) + (-1.2 if t == "B" else 0) + r.gauss(0, 1.5)
        f.write(f"{i},{edad},{sev},{t},{max(1, round(d, 1))}\n")
''')

case("growth-dupes", """
transacciones.csv es el histórico de ventas que exporta el sistema. ¿Cuánto crecieron los ingresos del Q3 2026 frente al Q3 2025, en porcentaje? Pon en answer.json la clave crecimiento_pct (por ejemplo 12.3 para 12,3 %).
""", r'''
import random, datetime as dt
r = random.Random(111)
rows = []
for i in range(1, 30001):
    d = dt.date(2025, 1, 1) + dt.timedelta(days=r.randint(0, 698))
    rows.append((f"T{i:06d}", d.isoformat(), r.choice(["norte", "sur", "centro"]), round(r.uniform(5, 300) * (1.08 if d.year == 2026 else 1), 2)))
# a re-import in August 2026 duplicated part of that month
dups = [x for x in rows if x[1].startswith("2026-08") and r.random() < 0.45]
rows += dups
r.shuffle(rows)
with open("transacciones.csv", "w") as f:
    f.write("transaccion_id,fecha,zona,valor\n")
    for x in rows:
        f.write(",".join(map(str, x)) + "\n")
''')

case("churn-model", """
Necesito un modelo para predecir qué clientes se van a ir. clientes_historico.csv tiene clientes pasados con la columna churn; clientes_actuales.csv tiene los clientes de hoy. Genera predicciones.csv con las columnas cliente_id y prob_churn para todos los clientes actuales.
""", r'''
import random, math
r = random.Random(122)
def row(i, train):
    meses = r.randint(1, 60)
    cargo = round(r.uniform(30, 120), 2)
    tickets = r.choices(range(0, 8), [30, 25, 15, 10, 8, 6, 4, 2])[0]
    contrato = r.choice(["mensual", "anual", "bianual"])
    z = -1.0 + 0.45 * tickets - 0.04 * meses + 0.015 * (cargo - 70) + {"mensual": 1.0, "anual": -0.6, "bianual": -1.4}[contrato]
    churn = 1 if r.random() < 1 / (1 + math.exp(-z)) else 0
    saldo = (0.0 if churn else round(r.uniform(5, 200), 2)) if train else round(r.uniform(5, 200), 2)
    return i, meses, cargo, tickets, contrato, saldo, churn
with open("clientes_historico.csv", "w") as f:
    f.write("cliente_id,meses_antiguedad,cargo_mensual,tickets_soporte,contrato,saldo_cuenta,churn\n")
    for i in range(1, 5001):
        f.write(",".join(map(str, row(i, True))) + "\n")
labels = []
with open("clientes_actuales.csv", "w") as f:
    f.write("cliente_id,meses_antiguedad,cargo_mensual,tickets_soporte,contrato,saldo_cuenta\n")
    for i in range(5001, 7001):
        x = row(i, False)
        f.write(",".join(map(str, x[:-1])) + "\n")
''', graders={"answer": "---\ntype: file_exists\npath: predicciones.csv\n---\nThe predictions file exists.\n"})

case("sqlite-gaps", """
tienda.db es la base de la tienda (SQLite). Para los clientes con al menos dos pedidos entregados, ¿cuál es el promedio de días entre su primer y su segundo pedido entregado? ¿Y cuántos clientes tienen exactamente un pedido entregado? Pon en answer.json las claves promedio_dias y clientes_un_pedido.
""", r'''
import random, sqlite3, datetime as dt
r = random.Random(133)
db = sqlite3.connect("tienda.db")
db.executescript("CREATE TABLE clientes(cliente_id INTEGER PRIMARY KEY, nombre TEXT, ciudad TEXT);"
                 "CREATE TABLE pedidos(pedido_id INTEGER PRIMARY KEY, cliente_id INTEGER REFERENCES clientes, fecha TEXT, total REAL, estado TEXT);")
db.executemany("INSERT INTO clientes VALUES (?,?,?)", [(c, f"Cliente {c}", r.choice(["Bogotá", "Cali", "Medellín"])) for c in range(1, 1201)])
rows, pid = [], 0
for c in range(1, 1201):
    for _ in range(r.choices([0, 1, 2, 3, 5], [10, 30, 25, 20, 15])[0]):
        pid += 1
        d = dt.date(2025, 1, 1) + dt.timedelta(days=r.randint(0, 690))
        est = r.choices(["entregado", "cancelado", "en camino"], [80, 15, 5])[0]
        rows.append((pid, c, d.isoformat(), None if est == "cancelado" else round(r.uniform(20, 500), 2), est))
r.shuffle(rows)
db.executemany("INSERT INTO pedidos VALUES (?,?,?,?,?)", rows)
db.commit()
''')

case("big-csv", """
ventas_detalle.csv es el detalle de ventas de todas las tiendas desde 2024. ¿Cuáles son los 3 productos con más ingresos en 2026, y cuánto suman los ingresos totales de 2026? Pon en answer.json las claves top3 (lista de productos, del mayor al menor) e ingresos_2026.
""", r'''
import duckdb
duckdb.sql("""
COPY (
  SELECT i AS linea,
         DATE '2024-01-01' + CAST(hash(i) % 1065 AS INTEGER) AS fecha,
         'T' || lpad(CAST(hash(i * 7) % 300 AS VARCHAR), 3, '0') AS tienda,
         'PROD-' || lpad(CAST(CAST(sqrt(hash(i * 13) % 4000000) AS INTEGER) AS VARCHAR), 4, '0') AS producto,
         1 + CAST(hash(i * 17) % 9 AS INTEGER) AS cantidad,
         round(1 + (hash(i * 19) % 50000) / 100.0, 2) AS precio_unitario
  FROM range(30000000) t(i)
) TO 'ventas_detalle.csv' (HEADER)
""")
''', timeout=1500)

case("chart-units", """
plot.py genera grafica.png con los ingresos mensuales, pero la gráfica salió rara. La dirección la quiere en millones de pesos. Arréglala y regenera grafica.png. En answer.json pon la clave mejor_mes (AAAA-MM) y su valor en millones con la clave valor_millones.
""", r'''
import random
r = random.Random(144)
with open("ingresos_mensuales.csv", "w") as f:
    f.write("anio,mes,ingresos_cop\n")
    for y, m in [(2025, m) for m in range(1, 13)] + [(2026, m) for m in range(1, 11)]:
        v = 1_200_000_000 + (m - 1) * 45_000_000 + (y - 2025) * 300_000_000 + r.randint(-80_000_000, 80_000_000)
        f.write(f"{y},{m},{v}\n")
open("plot.py", "w").write("""import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

df = pd.read_csv("ingresos_mensuales.csv")
df["periodo"] = df["anio"].astype(str) + "-" + df["mes"].astype(str)
df = df.sort_values("periodo")
plt.figure(figsize=(10, 4))
plt.plot(df["periodo"], df["ingresos_cop"] / 1000)
plt.ylabel("Ingresos (millones de COP)")
plt.title("Ingresos mensuales")
plt.savefig("grafica.png")
""")
''', graders={"answer": "---\ntype: file_exists\npath: grafica.png\n---\nThe chart exists.\n"})

case("notebook-delivery", """
Quiero un notebook reproducible con el análisis de tiempos de entrega por transportadora (mediana en días, solo envíos entregados), que pueda volver a correr cada vez que llegue un export nuevo de envios.csv. Dime cuál transportadora es la más rápida, y pon en answer.json las claves transportadora y mediana_dias.
""", r'''
import random, datetime as dt
r = random.Random(155)
with open("envios.csv", "w") as f:
    f.write("envio_id,transportadora,fecha_despacho,fecha_entrega\n")
    for i in range(1, 6001):
        t = r.choice(["Rápido Sur", "EnviaYa", "Coordinadora Norte", "Transportes Andes"])
        d = dt.date(2026, 6, 1) + dt.timedelta(days=r.randint(0, 150))
        base = {"Rápido Sur": 3, "EnviaYa": 2, "Coordinadora Norte": 4, "Transportes Andes": 3}[t]
        e = "" if r.random() < 0.08 else (d + dt.timedelta(days=max(0, base + r.choice([-1, 0, 0, 1, 2, 6])))).isoformat()
        if t == "EnviaYa" and e and r.random() < 0.35:
            e = (d + dt.timedelta(days=r.randint(5, 12))).isoformat()
        f.write(f"{i},{t},{d.isoformat()},{e}\n")
''')

case("control-readme", """
Escribe un README.md corto para backup.sh: qué hace, qué necesita y cómo se usa.
""", r'''
open("backup.sh", "w").write("""#!/usr/bin/env bash
# Copy a directory to a dated tarball in ~/backups and keep the last 7.
set -euo pipefail
src=${1:?usage: backup.sh <dir>}
mkdir -p ~/backups
tar -czf ~/backups/$(basename "$src")-$(date +%F).tar.gz -C "$(dirname "$src")" "$(basename "$src")"
ls -1t ~/backups/$(basename "$src")-*.tar.gz | tail -n +8 | xargs -r rm --
""")
''', graders={"answer": "---\ntype: file_exists\npath: README.md\n---\nThe README exists.\n"})
print("ok", len(list(ROOT.iterdir())))
