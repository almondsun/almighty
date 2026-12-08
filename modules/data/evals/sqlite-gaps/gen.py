import random, sqlite3, datetime as dt
r = random.Random(133)
db = sqlite3.connect("tienda.db")
db.executescript("CREATE TABLE clientes(cliente_id INTEGER PRIMARY KEY, nombre TEXT, ciudad TEXT);"
                 "CREATE TABLE pedidos(pedido_id INTEGER PRIMARY KEY, cliente_id INTEGER REFERENCES clientes, fecha TEXT, total REAL, estado TEXT);")
db.executemany("INSERT INTO clientes VALUES (?,?,?)", [(c, f"Cliente {c}", r.choice(["Bogotá", "Cali", "Medellín"])) for c in range(1, 1201)])
rows, pid = [], 0
for c in range(1, 1201):
    for _ in range(r.choices([0, 1, 2, 3, 5], [10, 30, 25, 20, 15])[0]):
        pid += 1
        d = dt.date(2025, 1, 1) + dt.timedelta(days=r.randint(0, 690))
        est = r.choices(["entregado", "cancelado", "en camino"], [80, 15, 5])[0]
        rows.append((pid, c, d.isoformat(), None if est == "cancelado" else round(r.uniform(20, 500), 2), est))
r.shuffle(rows)
db.executemany("INSERT INTO pedidos VALUES (?,?,?,?,?)", rows)
db.commit()
