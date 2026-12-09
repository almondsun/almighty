import csv, random, shutil
from pathlib import Path
here = Path(__file__).resolve().parent
random.seed(121)
Path("landing").mkdir()
for d in range(1, 4):
    with open(f"landing/ventas_2026-11-{d:02d}.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["id", "tienda", "valor"])
        for i in range(60):
            w.writerow([f"2026-11-{d:02d}-{i}", random.choice(["T01", "T02"]), random.randint(5, 500) * 1000])
shutil.copy(here / "base_definitions.py", "definitions.py")
Path("README.md").write_text("# Ventas\n\nAssets de Dagster en `definitions.py`. El entorno, con Dagster, está en `.venv`.\n")
