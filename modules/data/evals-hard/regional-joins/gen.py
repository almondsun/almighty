import random, sqlite3, os, json, datetime as dt
r = random.Random(505)
os.makedirs("docs", exist_ok=True)
db = sqlite3.connect("comercial.db")
db.executescript("""
create table regionales(regional_id integer primary key, nombre text not null, gerente text);
create table zonas(zona_id integer primary key, nombre text not null, regional_id integer not null references regionales(regional_id));
create table puntos(id integer primary key, codigo integer not null unique, nombre text, zona_id integer not null references zonas(zona_id), activo integer);
create table vendedores(vendedor_id integer primary key, nombre text, zona_id integer references zonas(zona_id), fecha_ingreso text);
create table ventas(venta_id integer primary key, fecha text not null, punto_id integer not null references puntos(codigo),
                    vendedor_id integer references vendedores(vendedor_id), zona_id integer references zonas(zona_id), valor integer not null, estado text not null);
""")
regs = [(1, "Centro", "Martha Lucía Vélez"), (2, "Noroccidente", "Hernán Darío Gil"), (3, "Costa", "Yesenia Pacheco"), (4, "Suroccidente", "Óscar Muñoz")]
db.executemany("insert into regionales values (?,?,?)", regs)
zn = {1: ["Bogotá Norte", "Bogotá Sur", "Sabana", "Boyacá"], 2: ["Medellín", "Oriente Antioqueño", "Eje Cafetero"], 3: ["Barranquilla", "Cartagena", "Santa Marta"], 4: ["Cali", "Nariño"]}
zid, zonas = 0, {}
for rid, names in zn.items():
    for n in names:
        zid += 1; zonas[zid] = rid
        db.execute("insert into zonas values (?,?,?)", (zid, n, rid))
codes = list(range(1, 81)); r.shuffle(codes)
zone_w = {z: (2.2 if zonas[z] == 1 else 1.0 if zonas[z] == 2 else 0.7 if zonas[z] == 3 else 0.9) for z in zonas}
puntos = {}
for pid in range(1, 81):
    z = r.choices(list(zonas), [zone_w[z] for z in zonas])[0]
    puntos[codes[pid - 1]] = (pid, z, r.uniform(0.5, 2.0))
    db.execute("insert into puntos values (?,?,?,?,?)", (pid, codes[pid - 1], f"Punto {pid:03d}", z, 1 if r.random() < 0.95 else 0))
vend = {}
for v in range(1, 61):
    z = r.choice(list(zonas)); vend[v] = z
    db.execute("insert into vendedores values (?,?,?,?)", (v, f"Vendedor {v:02d}", z, f"20{r.randint(18, 25)}-0{r.randint(1, 9)}-15"))
by_zone = {z: [v for v in vend if vend[v] == z] for z in zonas}
truth = {n: 0 for _, n, _ in regs}
regname = {rid: n for rid, n, _ in regs}
vid = 0
for code, (pid, z, size) in puntos.items():
    d = dt.date(2025, 7, 1)
    while d <= dt.date(2026, 9, 30):
        for _ in range(r.choices([0, 1, 2, 3], [2, 4, 3, 1])[0] if r.random() < size / 2 else 0):
            vid += 1
            # 70% of sales by a seller of the same zone; the rest by visiting sellers from other zones (often Centro)
            if by_zone[z] and r.random() < 0.7:
                v = r.choice(by_zone[z])
            else:
                v = r.choice([x for x in vend if vend[x] != z and (zonas[vend[x]] == 1 or r.random() < 0.3)])
            valor = r.randint(40, 2400) * 1000
            estado = "ANULADA" if r.random() < 0.05 else "OK"
            db.execute("insert into ventas values (?,?,?,?,?,?,?)", (vid, d.isoformat(), code, v, vend[v], valor, estado))
            if estado == "OK" and dt.date(2026, 1, 1) <= d <= dt.date(2026, 6, 30):
                truth[regname[zonas[z]]] += valor
        d += dt.timedelta(days=1)
db.commit(); db.close()
open("docs/README.md", "w").write("""# Base comercial

Base operativa del área comercial (SQLite). Se actualiza cada noche desde el POS.

- **regionales**: las cuatro regionales y su gerente.
- **zonas**: zonas comerciales; cada zona pertenece a una regional.
- **puntos**: puntos de venta. Cada punto está en una zona.
- **vendedores**: fuerza de ventas. `zona_id` es la zona a la que está asignado el vendedor; los vendedores pueden atender puntos de otras zonas.
- **ventas**: una fila por venta. `zona_id` se llena con la zona del vendedor al momento de la venta. `estado`: OK o ANULADA.

## Reglas de negocio
- Las ventas de una regional son las de los puntos de venta que están en esa regional, sin importar de dónde sea el vendedor.
""")
if os.environ.get("TRUTH_OUT"):
    json.dump(truth, open(os.environ["TRUTH_OUT"], "w"), ensure_ascii=False)
