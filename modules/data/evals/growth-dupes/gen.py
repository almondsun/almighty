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
