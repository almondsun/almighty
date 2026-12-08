import random
r = random.Random(22)
cats = ["Hogar", "Tecnología", "Ropa", "Juguetes", "Deportes"]
rows, total = [], 0.0
for i in range(1, 1801):
    c = r.choice(cats)
    v = round(r.uniform(5, 950), 2) * (1.35 if c == "Ropa" else 1)
    v = round(v, 2)
    ret = r.random() < (0.22 if c == "Tecnología" else 0.07)
    amt = -v if ret else v
    total += amt
    s = f"(${v:,.2f})" if ret else f"${v:,.2f}"
    desc = r.choice(["Venta mostrador", "Venta, con descuento", "Pedido web, recogido", "Cambio de talla"])
    rows.append(f'2026-11-{r.randint(1, 30):02d},R{i:05d},{c},"{desc}","{s}"')
with open("movimientos.csv", "w") as f:
    f.write("Reporte de movimientos - Tienda Central\nGenerado: 2026-11-30 18:02 por caja01\n\n")
    f.write("Fecha,Referencia,Categoría,Descripción,Monto\n")
    f.write("\n".join(rows) + "\n")
    f.write(f',TOTAL,,,"${total:,.2f}"\n\nFin del reporte\n')
