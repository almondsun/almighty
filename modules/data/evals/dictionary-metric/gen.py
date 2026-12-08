import random, datetime as dt, os
r = random.Random(66)
os.makedirs("data", exist_ok=True); os.makedirs("docs", exist_ok=True)
open("README.md", "w").write("# Analítica de la tienda\n\nExports en `data/`. Las definiciones de métricas del equipo están en `docs/`.\n")
open("docs/metricas.md", "w").write(
"# Definiciones de métricas\n\n## Cliente activo\n\nUn cliente está activo al cierre de un mes si, en los 30 días que terminan el último día de ese mes (incluido), "
"tiene al menos **dos compras pagadas**. Las compras reembolsadas no cuentan. Las cuentas de prueba (correo que termina en `@pruebas.tienda.co`) se excluyen siempre.\n\n"
"## Ticket promedio\n\nValor de las compras pagadas dividido entre su número.\n")
with open("data/usuarios.csv", "w") as f:
    f.write("usuario_id,email,fecha_registro\n")
    for u in range(1, 1501):
        dom = "pruebas.tienda.co" if r.random() < 0.05 else r.choice(["gmail.com", "hotmail.com", "outlook.com"])
        f.write(f"{u},usuario{u}@{dom},2025-{r.randint(1, 12):02d}-{r.randint(1, 28):02d}\n")
with open("data/compras.csv", "w") as f:
    f.write("compra_id,usuario_id,fecha,valor,estado\n")
    for i in range(1, 12001):
        d = dt.date(2026, 7, 1) + dt.timedelta(days=r.randint(0, 152))
        est = "reembolsada" if r.random() < 0.1 else "pagada"
        f.write(f"{i},{r.randint(1, 1500)},{d.isoformat()},{r.randint(10, 400) * 1000},{est}\n")
