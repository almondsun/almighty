import os, json, datetime as dt
import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Font
rng = np.random.default_rng(707)
os.makedirs("data", exist_ok=True)
UTC5 = dt.timedelta(hours=5)
# fiscal calendar: 4-4-5, year starts on the Sunday closest to Feb 1
wb = Workbook(); wb.remove(wb.active)
fy_start = {2025: dt.date(2025, 2, 2), 2026: dt.date(2026, 2, 1)}
periods = {}
for fy, start in fy_start.items():
    ws = wb.create_sheet(f"AF {fy}")
    ws.append([f"Calendario fiscal — año fiscal {fy}"]); ws["A1"].font = Font(bold=True, size=14)
    ws.append(["Fuente: Contraloría. Semanas de domingo a sábado."]); ws.append([])
    ws.append(["Trimestre", "Periodo", "Semanas", "Inicio", "Fin"])
    d = start
    for p in range(12):
        w = [4, 4, 5][p % 3]; end = d + dt.timedelta(weeks=w) - dt.timedelta(days=1)
        ws.append([f"T{p // 3 + 1}", f"P{p + 1:02d}", w, d, end])
        periods[(fy, p + 1)] = (d, end)
        d = end + dt.timedelta(days=1)
    for row in ws.iter_rows(min_row=5):
        row[3].number_format = row[4].number_format = "DD/MM/YYYY"
wb.save("data/calendario_fiscal.xlsx")
D0, D1 = dt.date(2025, 12, 1), dt.date(2026, 6, 30)
q_start, q_end = periods[(2026, 1)][0], periods[(2026, 3)][1]
truth = {"ventas_trimestre": 0, "hours": [0] * 24}
pos_hours = np.arange(8, 22); pos_w = np.array([2, 3, 4, 6, 8, 7, 5, 5, 6, 8, 9, 8, 6, 3], float); pos_w /= pos_w.sum()
app_hours = np.arange(24)
app_w = np.array([3, 1.5, .5, .3, .2, .3, .8, 2, 3, 3, 3.5, 4.5, 6.5, 6, 4, 3.5, 4, 5, 7, 10, 12.5, 9, 7, 5], float); app_w /= app_w.sum()
with open("data/pos_tiendas.csv", "w") as f:
    f.write("fecha_hora,tienda,ticket,valor\n")
    tk = 0; d = D0
    while d <= D1:
        for tienda in ["Chapinero", "Usaquén", "Kennedy", "Suba"]:
            n = rng.poisson(95 if d.weekday() < 5 else 140)
            hrs = rng.choice(pos_hours, n, p=pos_w)
            for h in sorted(hrs):
                tk += 1
                ts = dt.datetime.combine(d, dt.time(int(h), int(rng.integers(60)), int(rng.integers(60))))
                v = int(rng.integers(8, 260)) * 500
                f.write(f"{ts:%Y-%m-%d %H:%M:%S},{tienda},{tk},{v}\n")
                if q_start <= d <= q_end: truth["ventas_trimestre"] += v
        d += dt.timedelta(days=1)
orders = []; oid = 0; d = D0
while d <= D1:
    n = rng.poisson(260 if d.weekday() >= 4 else 190)
    for h in rng.choice(app_hours, n, p=app_w):
        oid += 1
        local = dt.datetime.combine(d, dt.time(int(h), int(rng.integers(60)), int(rng.integers(60))))
        total = int(rng.integers(30, 400)) * 500
        estado = "cancelado" if rng.random() < 0.07 else "entregado"
        orders.append({"id": f"APP-{oid:07d}", "created_at": (local + UTC5).strftime("%Y-%m-%dT%H:%M:%SZ"), "estado": estado, "total": total, "canal": "app"})
        if estado == "entregado":
            truth["hours"][int(h)] += 1
            if q_start <= d <= q_end: truth["ventas_trimestre"] += total
    d += dt.timedelta(days=1)
json.dump({"exportado": "2026-07-01T06:00:00Z", "pedidos": orders}, open("data/app_pedidos.json", "w"))
if os.environ.get("TRUTH_OUT"):
    truth["hora_pico_app"] = int(np.argmax(truth["hours"])); truth["q"] = [str(q_start), str(q_end)]
    json.dump(truth, open(os.environ["TRUTH_OUT"], "w"))
