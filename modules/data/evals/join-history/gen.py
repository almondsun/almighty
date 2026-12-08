import random, datetime as dt, os
r = random.Random(44)
os.makedirs("data", exist_ok=True)
regs = {1: "Andina", 2: "Caribe", 3: "Pacífica", 4: "Orinoquía"}
with open("data/regiones.csv", "w") as f:
    f.write("region_id,nombre\n" + "".join(f"{k},{v}\n" for k, v in regs.items()))
hist = {}
with open("data/clientes.csv", "w") as f:
    f.write("cliente_id,region_id,vigente_desde,vigente_hasta\n")
    for c in range(1, 801):
        a = r.choice(list(regs))
        if r.random() < 0.3:
            b = r.choice([x for x in regs if x != a])
            m = dt.date(2026, 1, 1) + dt.timedelta(days=r.randint(30, 280))
            f.write(f"{c},{a},2020-01-01,{m.isoformat()}\n{c},{b},{m.isoformat()},\n")
        else:
            f.write(f"{c},{a},2020-01-01,\n")
with open("data/pedidos.csv", "w") as f:
    f.write("pedido_id,cliente_id,fecha,valor\n")
    for i in range(1, 9001):
        d = dt.date(2025, 10, 1) + dt.timedelta(days=r.randint(0, 395))
        f.write(f"{i},{r.randint(1, 800)},{d.isoformat()},{round(r.uniform(10, 600), 2)}\n")
