import random
r = random.Random(99)
with open("pacientes.csv", "w") as f:
    f.write("paciente_id,edad,severidad,tratamiento,dias_estancia\n")
    for i in range(1, 3001):
        sev = r.choices(["leve", "moderada", "grave"], [0.45, 0.35, 0.20])[0]
        pb = {"leve": 0.2, "moderada": 0.5, "grave": 0.85}[sev]
        t = "B" if r.random() < pb else "A"
        base = {"leve": 3, "moderada": 6, "grave": 11}[sev]
        edad = r.randint(18, 90)
        d = base + 0.03 * (edad - 50) + (-1.2 if t == "B" else 0) + r.gauss(0, 1.5)
        f.write(f"{i},{edad},{sev},{t},{max(1, round(d, 1))}\n")
