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
