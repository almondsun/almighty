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
