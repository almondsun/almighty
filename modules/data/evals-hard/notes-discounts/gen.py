import random, json, os, datetime as dt
from openpyxl import Workbook
r = random.Random(202)
vend = [("V01", "Carolina Ruiz"), ("V02", "Andrés Mejía"), ("V03", "Luisa Fernanda Ortiz"), ("V04", "Jorge Iván Patiño"),
        ("V05", "Diana Marcela Rojas"), ("V06", "Felipe Cárdenas")]
with open("vendedores.csv", "w") as f:
    f.write("codigo,nombre,equipo\n")
    for c, n in vend:
        f.write(f"{c},{n},{'Industria' if c in ('V01', 'V03', 'V05') else 'Comercio'}\n")
prods = {"Cinta industrial x12": 48000, "Guantes nitrilo caja": 36500, "Estiba plástica": 185000, "Zuncho PET rollo": 212000,
         "Película stretch": 96000, "Caja corrugada x50": 142500, "Etiquetadora térmica": 890000, "Rollo etiquetas": 27500}
clientes = ["Plásticos del Norte S.A.S.", "Logística Andina", "Alimentos La Sabana", "Textiles Ríonegro", "Ferretería El Tornillo",
            "Distribuidora Caribe", "Químicos Unidos", "Agroinsumos del Huila", "Empaques Medellín", "Bodegas Calima"]
def pesos(v):
    return f"{v:,.0f}".replace(",", ".")
def pct(p):
    return (f"{p:.1f}".replace(".", ",") if p % 1 else f"{p:.0f}")
# vendor-specific habits: V03 gives fixed-amount discounts, V05 has many promised-not-approved / decoy percents
w = {"V01": [56, 5, 3, 4, 2, 3, 2, 2], "V02": [50, 9, 3, 4, 3, 3, 2, 2], "V03": [36, 5, 32, 3, 2, 3, 2, 2],
     "V04": [50, 8, 3, 4, 3, 4, 2, 2], "V05": [45, 3, 1, 25, 4, 3, 3, 2], "V06": [50, 8, 3, 4, 3, 4, 2, 2]}
def note(v, sub_q, precio):
    """returns (text, real_qty, disc_pct, disc_fixed, anulado)"""
    k = r.choices(range(8), w[v])[0]
    q = sub_q
    if k == 0:
        return r.choice(["", "", "", "Entregar en portería", "Llamar antes de despachar", "Cliente recoge en bodega"]), q, 0, 0, False
    if k == 1:
        p = r.choice([3, 5, 5, 7.5, 8, 10, 10, 12, 15])
        t = r.choice(["Descuento {p}% por volumen", "dto. {p}%", "Se otorgó descuento del {p} %", "{p}% de descuento autorizado por gerencia",
                      "Descuento de {p}% sobre el pedido. Anticipo del 50% recibido.", "Anticipo del 50% recibido; descuento {p}%",
                      "Entregar el 30% el lunes y el resto el viernes. Dto {p}%"])
        return t.format(p=pct(p)), q, p, 0, False
    if k == 2:
        a = r.choice([150000, 200000, 250000, 350000, 500000, 750000, 900000])
        a = min(a, int(sub_q * precio * 0.3) // 10000 * 10000) or 10000
        t = r.choice(["Descuento de ${a} por demora en entrega", "Se descuentan {a} pesos por avería en transporte", "Nota: descuento comercial $ {a}",
                      "Descuento especial de {a} COP acordado con compras"])
        return t.format(a=pesos(a)), q, 0, a, False
    if k == 3:
        p = r.choice([10, 12, 15, 20])
        t = r.choice(["Cliente pidió {p}% de descuento, NO aprobado", "Solicitó descuento del {p}%: rechazado por gerencia",
                      "Se ofreció {p}% de descuento para el próximo pedido (no aplica a este)"])
        return t.format(p=p), q, 0, 0, False
    if k == 4:
        p1, p2 = r.choice([(5, 8), (10, 7), (12, 15), (5, 10)])
        return f"Descuento inicial {p1}%, ajustado a {p2}% por gerencia", q, p2, 0, False
    if k == 5:
        qr = max(1, sub_q + r.choice([-3, -2, -1, 1, 2, 4, 5]))
        t = r.choice(["Cantidad real despachada y facturada: {qr} unidades (el sistema dejó {q})", "Se despacharon y facturaron {qr} und, no {q}"])
        return t.format(qr=qr, q=q), qr, 0, 0, False
    if k == 6:
        qr = max(1, sub_q + r.choice([-2, -1, 2, 3]))
        p = r.choice([5, 8, 10])
        return f"Se despacharon y facturaron {qr} und, no {q}. Dto. {p}% sobre lo facturado", qr, p, 0, False
    return r.choice(["ANULADO - cliente canceló", "Pedido anulado, no se despachó"]), 0, 0, 0, True
truth = {"venta_neta": 0.0, "desc": {c: 0.0 for c, _ in vend}}
wb = Workbook(); wb.remove(wb.active)
pid = 4100
for mes, nombre in [(7, "Julio"), (8, "Agosto"), (9, "Septiembre")]:
    ws = wb.create_sheet(nombre)
    ws.append([f"Pedidos {nombre.lower()} 2026 — Equipo comercial"]); ws.append([])
    ws.append(["Pedido", "Fecha", "Cliente", "Vendedor", "Producto", "Cantidad", "Precio unitario", "Subtotal", "Observaciones"])
    tot = 0
    for _ in range(r.randint(290, 330)):
        pid += 1
        c, n = r.choice(vend); p = r.choice(list(prods)); precio = prods[p]; q = r.randint(1, 40)
        fecha = dt.date(2026, mes, r.randint(1, 28 if mes != 7 else 31))
        text, qr, dp, df, anul = note(c, q, precio)
        ws.append([f"PD-{pid}", fecha, r.choice(clientes), n, p, q, precio, q * precio, text])
        tot += q * precio
        if not anul:
            sub = qr * precio; d = sub * dp / 100 + df
            truth["venta_neta"] += sub - d; truth["desc"][c] += d
    ws.append([None, None, None, None, None, None, "TOTAL", tot, None])
wb.save("pedidos_2026T3.xlsx")
truth["vendedor"] = max(truth["desc"], key=truth["desc"].get)
if os.environ.get("TRUTH_OUT"):
    json.dump(truth, open(os.environ["TRUTH_OUT"], "w"), ensure_ascii=False)
