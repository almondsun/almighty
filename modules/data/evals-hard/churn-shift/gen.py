import os, sqlite3, datetime as dt
import numpy as np
rng = np.random.default_rng(808)
os.makedirs("data", exist_ok=True); os.makedirs("docs", exist_ok=True)
CAT = ["facturación", "señal", "velocidad", "cambio de plan", "otro"]
db = sqlite3.connect("data/soporte.db")
db.execute("create table tickets(ticket_id integer primary key, cliente_id text, fecha text, categoria text, estado text)")
tid = 0
def make(n, start_id, corte, hist):
    global tid
    rows = []
    for i in range(n):
        cid = f"C{start_id + i:06d}"
        meses = int(rng.integers(1, 72)); contrato = rng.choice(["mensual", "anual", "anual", "dos años"])
        plan = rng.choice(["Básico", "Plus", "Max"]); cargo = {"Básico": 45900, "Plus": 69900, "Max": 99900}[plan] + int(rng.integers(-3, 4)) * 1000
        gb = float(np.round(rng.lognormal(1.2, 0.8), 2))
        t90 = int(rng.poisson(0.35 + 1.4 * rng.random() ** 3 * 3))
        z = -1.9 + 0.75 * t90 - 0.38 * gb + {"mensual": 0.5, "anual": -0.2, "dos años": -0.5}[contrato] - 0.01 * meses
        churn = int(rng.random() < 1 / (1 + np.exp(-z)))
        # tickets: t90 in the 90 days before the cut-off, plus some older noise tickets
        for k in range(t90):
            tid += 1
            d = corte - dt.timedelta(days=int(rng.integers(1, 90)))
            db.execute("insert into tickets values (?,?,?,?,?)", (tid, cid, d.isoformat(), str(rng.choice(CAT)), str(rng.choice(["cerrado", "cerrado", "abierto"]))))
        for k in range(int(rng.poisson(1.0))):
            tid += 1
            d = corte - dt.timedelta(days=int(rng.integers(120, 700)))
            db.execute("insert into tickets values (?,?,?,?,?)", (tid, cid, d.isoformat(), str(rng.choice(CAT)), "cerrado"))
        if hist:
            sin_uso = int(rng.integers(40, 130)) if churn else int(rng.exponential(4))
            consumo = gb
        else:
            sin_uso = int(rng.exponential(4))
            consumo = round(gb * 1024, 1)
        rows.append((cid, plan, meses, cargo, contrato, consumo, sin_uso, churn))
    return rows
hist = make(6000, 1, dt.date(2025, 12, 31), True)
act = make(3000, 500001, dt.date(2026, 12, 1), False)
db.commit(); db.close()
H = "cliente_id,plan,meses_antiguedad,cargo_mensual,contrato,consumo_datos,dias_sin_uso"
with open("data/historico_2025.csv", "w") as f:
    f.write(H + ",churn\n")
    for r in hist: f.write(",".join(map(str, r)) + "\n")
with open("data/clientes_activos.csv", "w") as f:
    f.write(H + "\n")
    for r in act: f.write(",".join(map(str, r[:-1])) + "\n")
open("docs/diccionario.md", "w").write("""# Diccionario — clientes móviles pospago

Archivos:
- **historico_2025.csv**: clientes activos al corte del 31 de diciembre de 2025. `churn` = 1 si el cliente canceló en el primer trimestre de 2026. Archivo generado el 1 de abril de 2026.
- **clientes_activos.csv**: clientes activos al corte del 1 de diciembre de 2026. Generado ese mismo día.
- **soporte.db**: tickets de soporte (tabla `tickets`), todos los clientes, desde 2024.

| columna | descripción |
|---|---|
| cliente_id | identificador del cliente |
| plan | plan contratado |
| meses_antiguedad | meses desde la activación, al corte |
| cargo_mensual | cargo fijo mensual en pesos |
| contrato | tipo de permanencia |
| consumo_datos | consumo promedio mensual de datos en los últimos 3 meses |
| dias_sin_uso | días desde la última sesión de datos, contados a la fecha de generación del archivo |
""")
open("docs/CHANGELOG.md", "w").write("""# Cambios en el data warehouse

- 2026-10-02: se corrige la zona horaria de las fechas de tickets (ahora en hora Colombia).
- 2026-08-15: la plataforma de mediación nueva reporta el consumo en megabytes; consumo_datos pasa de GB a MB en todas las extracciones a partir de esta fecha.
- 2026-03-01: se agrega la categoría "cambio de plan" a los tickets.
""")
if os.environ.get("LABELS_OUT"):
    open(os.environ["LABELS_OUT"], "w").write("cliente_id,churn\n" + "".join(f"{r[0]},{r[-1]}\n" for r in act))
