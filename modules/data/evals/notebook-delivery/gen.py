import random, datetime as dt
r = random.Random(155)
with open("envios.csv", "w") as f:
    f.write("envio_id,transportadora,fecha_despacho,fecha_entrega\n")
    for i in range(1, 6001):
        t = r.choice(["Rápido Sur", "EnviaYa", "Coordinadora Norte", "Transportes Andes"])
        d = dt.date(2026, 6, 1) + dt.timedelta(days=r.randint(0, 150))
        base = {"Rápido Sur": 4, "EnviaYa": 2, "Coordinadora Norte": 5, "Transportes Andes": 3}[t]
        e = "" if r.random() < 0.08 else (d + dt.timedelta(days=max(0, base + r.choice([0, 0, 1, 1, 2])))).isoformat()
        if t == "EnviaYa" and e and r.random() < 0.3:
            e = (d + dt.timedelta(days=r.randint(15, 30))).isoformat()
        f.write(f"{i},{t},{d.isoformat()},{e}\n")
