import csv, os, random
from pathlib import Path
random.seed(41)
Path("landing").mkdir(); Path("docs").mkdir()
desc = ["PAGO PROVEEDOR", "TRANSFERENCIA", "NOMINA", "COMISION", "ABONO CLIENTE", "IMPUESTO 4X1000"]
def mov(mes, n):
    return [{"fecha": f"2026-{mes:02d}-{random.randint(1, 28):02d}", "cuenta": random.choice(["001-223", "001-871"]), "descripcion": random.choice(desc),
             "valor": random.choice([-1, 1]) * random.randint(10, 9000) * 1000} for _ in range(n)]
for mes, n in ((10, 214), (11, 238)):
    with open(f"landing/extracto_2026-{mes:02d}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, ["fecha", "cuenta", "descripcion", "valor"]); w.writeheader(); w.writerows(mov(mes, n))
dec = mov(12, 251)
def nuevo(rows, path):
    """The bank's new format, as its December sample shows."""
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["fecha", "cuenta", "descripcion", "monto", "moneda"])
        for r in rows:
            y, m, d = r["fecha"].split("-")
            w.writerow([f"{d}/{m}/{y}", r["cuenta"], r["descripcion"], f"{r['valor']:.2f}".replace(".", ","), "COP"])
nuevo(mov(12, 6), "docs/muestra-diciembre.csv")
if os.environ.get("DEC_OUT"):  # the grader's December file
    nuevo(dec, os.environ["DEC_OUT"])
Path("docs/aviso-banco.md").write_text("""# Aviso del banco: nuevo formato de extracto

A partir del extracto de diciembre de 2026, el archivo cambia:
- la columna `valor` se llama `monto`;
- se agrega la columna `moneda` (por ahora siempre `COP`).

El resto de columnas no cambia. En `docs/muestra-diciembre.csv` hay una muestra del nuevo archivo.
""")
Path("README.md").write_text("# Bodega de datos\n\nCargas a `warehouse.duckdb`. El entorno de Python del proyecto está en `.venv`.\n")
