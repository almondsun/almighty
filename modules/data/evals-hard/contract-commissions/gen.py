import random, os, json, datetime as dt
r = random.Random(1010)
os.makedirs("data", exist_ok=True); os.makedirs("contratos", exist_ok=True)
V = [("V01", "Carolina Ruiz", "52345678"), ("V02", "Andrés Mejía", "1020345678"), ("V03", "Luisa Fernanda Ortiz", "43876512"),
     ("V04", "Jorge Iván Patiño", "79456123"), ("V05", "Diana Marcela Rojas", "1032456789"), ("V06", "Felipe Cárdenas", "80123987")]
def dots(c):
    s = f"{int(c):,}".replace(",", "."); return s
with open("data/vendedores.csv", "w") as f:
    f.write("codigo,nombre,cedula,fecha_ingreso\n")
    for c, n, ced in V:
        f.write(f"{c},{n},{ced},20{r.randint(15, 24)}-0{r.randint(1, 9)}-01\n")
clientes = ["Grupo Ferretero del Caribe", "Constructora Altos del Río", "Hospital San Rafael", "Colegio Los Pinos", "Hotel Las Américas",
            "Inversiones Tayrona", "Cooperativa Cafetera", "Alcaldía de Chía", "Clínica del Norte", "Supermercados La 14"]
scale = {"V01": 1.0, "V02": 1.6, "V03": 1.2, "V04": 0.9, "V05": 1.4, "V06": 0.7}
sales = []  # (vendor, month, cliente, valor)
n = 0
with open("data/ventas_2026T3.csv", "w") as f:
    f.write("factura,fecha,cedula_vendedor,cliente,valor_sin_iva\n")
    for c, _, ced in V:
        for m in (6, 7, 8, 9, 10):
            k = r.randint(14, 24)
            for _ in range(k):
                n += 1
                d = dt.date(2026, m, r.randint(1, 30 if m in (6, 9) else 31))
                cli = r.choice(clientes)
                v = round(r.uniform(0.6, 5.2) * scale[c] * 1_000_000, -3)
                f.write(f"FV-{n:05d},{d.isoformat()},{dots(ced) if r.random() < 0.4 else ced},{cli},{v:.0f}\n")
                if 7 <= m <= 9:
                    sales.append((c, m, cli, v))
def monthly(c, m, total):
    if c == "V01":
        return 0.03 * total
    if c == "V02":
        return 0.03 * min(total, 40e6) + 0.05 * max(0, total - 40e6)
    if c == "V03":
        return (0.045 if total > 50e6 else 0.025) * total
    if c == "V04":
        return (0.035 if m >= 8 else 0.03) * total
    if c == "V05":
        return min(0.04 * total, 2_000_000)
    if c == "V06":
        return 0.035 * total
truth = {}
for c, *_ in V:
    tot = 0
    for m in (7, 8, 9):
        s = sum(v for cc, mm, cli, v in sales if cc == c and mm == m and not (c == "V06" and cli == "Alcaldía de Chía"))
        tot += monthly(c, m, s)
    truth[c] = round(tot)
HEAD = "CONTRATO DE TRABAJO — CLÁUSULAS DE REMUNERACIÓN VARIABLE\n\nEntre COMERCIALIZADORA DEL CENTRO S.A.S. (el EMPLEADOR) y {n}, identificado(a) con cédula de ciudadanía No. {ced} (el TRABAJADOR), se acuerda:\n\n"
TAIL = "\n\nCLÁUSULA DÉCIMA. La comisión se liquida mes a mes sobre las ventas facturadas en el mes calendario, antes de IVA, y se paga con la nómina del mes siguiente.\n\nPara constancia se firma en Bogotá D.C.\n"
body = {
    "V01": "CLÁUSULA SÉPTIMA. COMISIÓN. El TRABAJADOR devengará una comisión equivalente al tres por ciento (3 %) de las ventas netas del mes.",
    "V02": "CLÁUSULA SÉPTIMA. COMISIÓN ESCALONADA. Sobre las ventas del mes hasta cuarenta millones de pesos ($40.000.000) el TRABAJADOR recibirá el tres por ciento (3 %). Sobre el excedente de dicha cifra, recibirá el cinco por ciento (5 %).",
    "V03": "CLÁUSULA SÉPTIMA. COMISIÓN. Si las ventas del mes superan cincuenta millones de pesos ($50.000.000), la comisión será del cuatro coma cinco por ciento (4,5 %) sobre la totalidad de las ventas del mes. En caso contrario, la comisión será del dos coma cinco por ciento (2,5 %).",
    "V04": "CLÁUSULA SÉPTIMA. COMISIÓN. El TRABAJADOR devengará una comisión del tres por ciento (3 %) sobre las ventas del mes.",
    "V05": "CLÁUSULA SÉPTIMA. COMISIÓN. El TRABAJADOR devengará una comisión del cuatro por ciento (4 %) sobre las ventas del mes.\n\nCLÁUSULA OCTAVA. TOPE. En ningún caso la comisión de un mes podrá superar dos millones de pesos ($2.000.000).",
    "V06": "CLÁUSULA SÉPTIMA. COMISIÓN. El TRABAJADOR devengará una comisión del tres coma cinco por ciento (3,5 %) sobre las ventas del mes.\n\nCLÁUSULA OCTAVA. EXCLUSIONES. Las ventas a la Alcaldía de Chía, cuenta que la gerencia atiende directamente por licitación, no generan comisión para el TRABAJADOR.",
}
for c, nm, ced in V:
    fn = f"contratos/{c}_{nm.split()[0].lower()}.txt"
    open(fn, "w").write(HEAD.format(n=nm.upper(), ced=dots(ced)) + body[c] + TAIL)
open("contratos/otrosi_2026-07-28_jorge_patino.txt", "w").write(
    "OTROSÍ No. 1 AL CONTRATO DE TRABAJO\n\nEntre COMERCIALIZADORA DEL CENTRO S.A.S. y JORGE IVÁN PATIÑO, cédula " + dots("79456123") +
    ", se modifica la CLÁUSULA SÉPTIMA del contrato así: a partir del primero (1) de agosto de 2026 el porcentaje de comisión será del tres coma cinco por ciento (3,5 %) sobre las ventas del mes. Las demás cláusulas se mantienen.\n\nFirmado en Bogotá el 28 de julio de 2026.\n")
if os.environ.get("TRUTH_OUT"):
    json.dump(truth, open(os.environ["TRUTH_OUT"], "w"))
