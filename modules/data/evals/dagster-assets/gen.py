import csv, random
from pathlib import Path
random.seed(111)
Path("landing").mkdir()
def day(d, neg=False):
    rows = [{"id": f"{d}-{i}", "tienda": random.choice(["T01", "T02", "T03"]), "valor": random.randint(5, 500) * 1000} for i in range(random.randint(80, 140))]
    if neg:
        rows[5]["valor"] = -35000
    return rows
days = {f"2026-11-{d:02d}": day(f"2026-11-{d:02d}", neg=(d == 4)) for d in range(1, 6)}
for d, rows in days.items():
    with open(f"landing/ventas_{d}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, ["id", "tienda", "valor"]); w.writeheader(); w.writerows(rows)
Path("README.md").write_text("# Ventas\n\nCada día llega `landing/ventas_AAAA-MM-DD.csv`. El entorno, con Dagster, está en `.venv`.\n")
