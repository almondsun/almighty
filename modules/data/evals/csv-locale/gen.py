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
