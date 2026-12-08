import random
from openpyxl import Workbook
from openpyxl.styles import Font
r = random.Random(55)
prods = ["Cuaderno", "Lapicero", "Morral", "Calculadora", "Regla", "Marcador", "Carpeta", "Tijeras", "Pegante", "Borrador", "Compás", "Agenda"]
wb = Workbook(); wb.remove(wb.active)
for q, extra in [("Q1", []), ("Q2", ["Lonchera"]), ("Q3", ["Lonchera"])]:
    ws = wb.create_sheet(f"{q} 2026")
    ws["A1"] = f"Ventas por producto — {q} 2026"; ws["A1"].font = Font(bold=True, size=14); ws.merge_cells("A1:E1")
    ws["A3"] = "Producto"; ws.merge_cells("A3:A4")
    ws["B3"] = "Canal tienda"; ws.merge_cells("B3:C3"); ws["D3"] = "Canal online"; ws.merge_cells("D3:E3")
    for col, h in zip("BCDE", ["Unidades", "Valor", "Unidades", "Valor"]):
        ws[f"{col}4"] = h
    items = prods + extra
    r.shuffle(items)
    row = 5
    tot = [0, 0, 0, 0]
    for p in items:
        boost = {"Q1": 1.0, "Q2": 1.1, "Q3": 1.25}[q] * (1.6 if p == "Agenda" and q == "Q3" else 1) * (1.5 if p == "Morral" and q == "Q3" else 1)
        u1, u2 = r.randint(50, 400), r.randint(20, 300)
        price = {"Morral": 85000, "Calculadora": 60000, "Agenda": 52000, "Lonchera": 70000}.get(p, 6000)
        vals = [u1, round(u1 * price * boost), u2, round(u2 * price * boost * 0.95)]
        for col, v in zip("ABCDE", [p] + vals):
            ws[f"{col}{row}"] = v
        tot = [a + b for a, b in zip(tot, vals)]
        row += 1
    ws[f"A{row}"] = "Total"
    for col, v in zip("BCDE", tot):
        ws[f"{col}{row}"] = v
ws = wb.create_sheet("Notas")
ws["A1"] = "Valores en pesos colombianos. Online incluye marketplace desde Q2."
wb.save("ventas_2026.xlsx")
