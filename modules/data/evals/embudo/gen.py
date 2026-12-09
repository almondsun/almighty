"""Web events for a purchase funnel, with internal traffic and out-of-order events. TRUTH=1 writes truth.json."""
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

PASOS = ["visita", "producto", "carrito", "pago"]
CANALES = ["web", "móvil", "app"]
r = np.random.default_rng(31)
rows = []
for u in range(1, 40001):
    canal = r.choice(CANALES, p=[.45, .35, .2])
    t = pd.Timestamp("2026-11-01") + pd.Timedelta(int(r.integers(0, 29 * 24 * 3600)), "s")
    p = {"web": [.55, .4, .5], "móvil": [.45, .3, .4], "app": [.65, .5, .6]}[canal]
    n = 1
    for q in p:
        if r.random() < q:
            n += 1
        else:
            break
    seq = PASOS[:n]
    # Some users reach the cart without ever opening a product (a shared cart link): their later steps
    # do not follow the funnel.
    if n >= 3 and r.random() < .08:
        seq = [s for s in seq if s != "producto"]
    for s in seq:
        t += pd.Timedelta(int(r.integers(5, 900)), "s")
        rows.append((u, t, s, canal))
        if r.random() < .1:  # the tracker fires twice
            rows.append((u, t + pd.Timedelta(1, "s"), s, canal))
    # A second session on another channel for some users.
    if r.random() < .15:
        c2 = r.choice([c for c in CANALES if c != canal])
        t2 = t + pd.Timedelta(int(r.integers(3600, 5 * 86400)), "s")
        for s in PASOS[: int(r.integers(1, 3))]:
            t2 += pd.Timedelta(int(r.integers(5, 900)), "s")
            rows.append((u, t2, s, c2))
ev = pd.DataFrame(rows, columns=["usuario_id", "ts", "evento", "canal"])
ev["es_interno"] = 0
qa = r.choice(ev.usuario_id.unique(), 1500, replace=False)  # QA and staff accounts, flagged
ev.loc[ev.usuario_id.isin(qa), "es_interno"] = 1
for u in qa[:600]:  # staff walk the whole funnel in tests
    t = pd.Timestamp("2026-11-10 09:00") + pd.Timedelta(int(r.integers(0, 15 * 86400)), "s")
    ev = pd.concat([ev, pd.DataFrame([(u, t + pd.Timedelta(i * 30, "s"), s, "web", 1) for i, s in enumerate(PASOS)], columns=ev.columns)])
ev = ev.sample(frac=1, random_state=32).reset_index(drop=True)  # the export is not ordered
ev["ts"] = ev.ts.dt.strftime("%Y-%m-%dT%H:%M:%S")
Path("data").mkdir(exist_ok=True)
ev.to_csv("data/eventos.csv", index=False)
Path("docs").mkdir(exist_ok=True)
Path("docs/embudo.md").write_text("""# Embudo de compra

Pasos: `visita` → `producto` → `carrito` → `pago`.

Un usuario cuenta en un paso si hizo ese evento después de haber llegado al paso anterior. Por canal, se cuentan solo los eventos de ese canal. El tráfico interno (`es_interno = 1`) no cuenta.
""")
Path("README.md").write_text("# Analítica web\n\n`data/eventos.csv`: un evento por fila, exportado del tracker (sin orden).\n")


def funnel(df):
    # November only: the export also holds the first days of December.
    df = df[(df.es_interno == 0) & (df.ts < "2026-12-01")].sort_values(["usuario_id", "ts"])
    reached = [0, 0, 0, 0]
    for _, g in df.groupby("usuario_id"):
        k = 0
        for e in g.evento:
            if k < 4 and e == PASOS[k]:
                k += 1
        for i in range(k):
            reached[i] += 1
    return reached


if os.environ.get("TRUTH"):
    tot, mov = funnel(ev), funnel(ev[ev.canal == "móvil"])
    naive = [int(ev[(ev.es_interno == 0) & (ev.ts < "2026-12-01") & (ev.evento == s)].usuario_id.nunique()) for s in PASOS]
    Path("truth.json").write_text(json.dumps({"todos": tot, "movil": mov, "naive": naive}))
