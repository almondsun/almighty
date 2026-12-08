import random
r = random.Random(88)
sid = 0
with open("sesiones.csv", "w") as f:
    f.write("sesion_id,usuario_id,grupo,fecha,convirtio\n")
    for u in range(1, 9001):
        g = "tratamiento" if u % 2 else "control"
        p = 0.112 if g == "tratamiento" else 0.10
        conv = r.random() < p
        n = r.randint(1, 6) + (r.randint(4, 12) if conv else 0)
        which = r.randrange(n) if conv else -1
        for k in range(n):
            sid += 1
            f.write(f"S{sid:06d},U{u:05d},{g},2026-11-{r.randint(1, 30):02d},{1 if k == which else 0}\n")
