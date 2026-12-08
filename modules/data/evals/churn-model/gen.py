import random, math, os
r = random.Random(122)
def row(i, train):
    meses = r.randint(1, 60)
    cargo = round(r.uniform(30, 120), 2)
    tickets = r.choices(range(0, 8), [30, 25, 15, 10, 8, 6, 4, 2])[0]
    contrato = r.choice(["mensual", "anual", "bianual"])
    z = -1.0 + 0.45 * tickets - 0.04 * meses + 0.015 * (cargo - 70) + {"mensual": 1.0, "anual": -0.6, "bianual": -1.4}[contrato]
    churn = 1 if r.random() < 1 / (1 + math.exp(-z)) else 0
    saldo = (0.0 if churn else round(r.uniform(5, 200), 2)) if train else round(r.uniform(5, 200), 2)
    return i, meses, cargo, tickets, contrato, saldo, churn
with open("clientes_historico.csv", "w") as f:
    f.write("cliente_id,meses_antiguedad,cargo_mensual,tickets_soporte,contrato,saldo_cuenta,churn\n")
    for i in range(1, 5001):
        f.write(",".join(map(str, row(i, True))) + "\n")
labels = []
with open("clientes_actuales.csv", "w") as f:
    f.write("cliente_id,meses_antiguedad,cargo_mensual,tickets_soporte,contrato,saldo_cuenta\n")
    for i in range(5001, 7001):
        x = row(i, False)
        f.write(",".join(map(str, x[:-1])) + "\n")
        labels.append(f"{x[0]},{x[-1]}\n")
if os.environ.get("LABELS_OUT"):
    open(os.environ["LABELS_OUT"], "w").write("cliente_id,churn\n" + "".join(labels))
