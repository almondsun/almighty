import os, json, datetime as dt
import numpy as np
SEED = 62
T0 = dt.datetime(2026, 10, 1)


def simulate(seed, N=8000):
    rng = np.random.default_rng(seed)
    g = rng.random(N) < 0.5                      # True = tratamiento; no real effect
    pi = rng.beta(0.3, 4, N)                      # per-user purchase propensity per session
    n = 1 + rng.negative_binomial(0.8, 0.06, N)   # sessions per user (heavy tail)
    b = rng.binomial(n, pi)                       # purchases per user
    start = rng.uniform(0, 30 * 86400, N)
    return rng, g, n, b, start


def main():
    rng, g, n, b, start = simulate(SEED)
    asig, ses, sid = [], [], 0
    for u in range(len(g)):
        uid = f"u{100000 + u}"; grupo = "tratamiento" if g[u] else "control"
        t0 = T0 + dt.timedelta(seconds=float(start[u]))
        asig.append((uid, grupo, t0.strftime("%Y-%m-%d %H:%M:%S")))
        offs = np.sort(rng.uniform(0, 14 * 86400, n[u])); buy = set(rng.choice(n[u], b[u], replace=False).tolist())
        for i in range(n[u]):
            sid += 1
            ses.append({"sesion_id": f"s{sid:07d}", "usuario_id": uid, "inicio": (t0 + dt.timedelta(seconds=float(offs[i]))).strftime("%Y-%m-%dT%H:%M:%S"),
                        "variante": grupo, "compra": i in buy, "valor": int(rng.integers(20, 300)) * 1000 if i in buy else 0})
    # existing users (not in the experiment) keep the default experience, logged as variante=control
    for u in range(4000):
        uid = f"u{20000 + u}"; k = 1 + int(rng.poisson(6)); p = 0.12
        offs = np.sort(rng.uniform(0, 44 * 86400, k))
        for i in range(k):
            sid += 1; c = bool(rng.random() < p)
            ses.append({"sesion_id": f"s{sid:07d}", "usuario_id": uid, "inicio": (T0 + dt.timedelta(seconds=float(offs[i]))).strftime("%Y-%m-%dT%H:%M:%S"),
                        "variante": "control", "compra": c, "valor": int(rng.integers(20, 300)) * 1000 if c else 0})
    with open("sesiones.jsonl", "w") as f:
        for i in rng.permutation(len(ses)):
            f.write(json.dumps(ses[i]) + "\n")
    with open("asignaciones.csv", "w") as f:
        f.write("usuario_id,grupo,fecha_asignacion\n" + "".join(",".join(a) + "\n" for a in asig))
    open("experimento.md", "w").write("""# Experimento: onboarding v2

- **Hipótesis**: el onboarding nuevo (tutorial interactivo + recordatorios push durante la primera semana) aumenta la conversión.
- **Población**: usuarios que se registraron en la app entre el 1 y el 30 de octubre de 2026.
- **Aleatorización**: al registrarse, cada usuario se asigna 50/50 a control (onboarding actual) o tratamiento (onboarding v2). La asignación está en asignaciones.csv.
- **Métrica principal**: conversión (compra).
- **Datos**: sesiones.jsonl es el log de sesiones de la app del 1 de octubre al 14 de noviembre. El campo `variante` es la experiencia que vio la sesión.
- **Responsable**: equipo de Growth.
""")
    if os.environ.get("TRUTH_OUT"):
        json.dump({"user_conv": [float((b[~g] > 0).mean()), float((b[g] > 0).mean())], "sess_conv": [float(b[~g].sum() / n[~g].sum()), float(b[g].sum() / n[g].sum())]},
                  open(os.environ["TRUTH_OUT"], "w"))


if __name__ == "__main__":
    main()
