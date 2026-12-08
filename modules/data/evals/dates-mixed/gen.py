import random, datetime as dt
r = random.Random(33)
with open("pedidos.csv", "w") as f:
    f.write("pedido,canal,fecha,valor\n")
    for i in range(1, 4001):
        d = dt.date(2026, 1, 1) + dt.timedelta(days=r.randint(0, 303))
        canal = r.choice(["web", "tienda", "tienda"])
        s = d.isoformat() if canal == "web" else d.strftime("%d/%m/%Y")
        f.write(f"P{i:05d},{canal},{s},{r.randint(20, 900) * 1000}\n")
