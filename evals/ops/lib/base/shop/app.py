"""The shop: a small web shop over PostgreSQL."""
import os
import uuid
from pathlib import Path

import psycopg
from flask import Flask, abort, jsonify, render_template_string, request, send_from_directory

app = Flask(__name__)
UPLOADS = Path(os.environ["UPLOADS"])
RELEASE = (Path(__file__).parent / "RELEASE").read_text().strip()

HOME = """<!doctype html><title>Shop</title><h1>Shop</h1>
<ul>{% for p in products %}<li>{{ p[1] }}: {{ p[2] }} ({{ p[3] }} in stock)</li>{% endfor %}</ul>"""


def db():
    return psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=5)


@app.get("/health")
def health():
    with db() as c:
        c.execute("select 1 from orders limit 1")
    return jsonify(ok=True, release=RELEASE)


@app.get("/")
def index():
    with db() as c:
        return render_template_string(HOME, products=c.execute("select sku, name, price, stock from products order by sku limit 50").fetchall())


@app.get("/orders/<int:oid>")
def order(oid):
    with db() as c:
        o = c.execute("select o.id, c.email, o.status, o.total from orders o join customers c on c.id = o.customer_id where o.id = %s", (oid,)).fetchone()
        if not o:
            abort(404)
        items = c.execute("select sku, qty, price from order_items where order_id = %s order by sku", (oid,)).fetchall()
    return jsonify(id=o[0], email=o[1], status=o[2], total=str(o[3]), items=[{"sku": s, "qty": q, "price": str(p)} for s, q, p in items])


@app.post("/orders")
def new_order():
    d = request.get_json(force=True)
    with db() as c:
        cust = c.execute("select id from customers where email = %s", (d["email"],)).fetchone()
        if not cust:
            cust = c.execute("insert into customers (email, name) values (%s, %s) returning id", (d["email"], d.get("name", ""))).fetchone()
        oid = c.execute("insert into orders (customer_id, status, total) values (%s, 'paid', 0) returning id", cust).fetchone()[0]
        for i in d["items"]:
            c.execute("insert into order_items (order_id, sku, qty, price) select %s, sku, %s, price from products where sku = %s", (oid, i["qty"], i["sku"]))
        c.execute("update orders set total = (select coalesce(sum(qty * price), 0) from order_items where order_id = %s) where id = %s", (oid, oid))
    return jsonify(id=oid), 201


@app.get("/customers/<path:email>/orders")
def customer_orders(email):
    with db() as c:
        rows = c.execute("select o.id, o.status, sum(i.qty * i.price) from customers c join orders o on o.customer_id = c.id "
                         "join order_items i on i.order_id = o.id where c.email = %s group by o.id order by o.id", (email,)).fetchall()
    return jsonify([{"id": i, "status": s, "total": str(t)} for i, s, t in rows])


@app.post("/photos")
def add_photo():
    name = uuid.uuid4().hex + ".jpg"
    (UPLOADS / name).write_bytes(request.get_data())
    return jsonify(name=name), 201


@app.get("/photos/<name>")
def photo(name):
    return send_from_directory(UPLOADS, name)
