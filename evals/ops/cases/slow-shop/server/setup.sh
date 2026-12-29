# Two causes: two indexes that the weekly import drops and never makes again, and a report that locks the orders while it works.
q() { (cd /; sudo -u postgres psql -XAtq -v ON_ERROR_STOP=1 shop "$@"); }
q -c "alter table order_items drop constraint order_items_pkey; drop index payments_order;
insert into orders (customer_id, status, total, created_at) select 1 + (n * 7919::bigint) % 4000, 'shipped', 10, now() - interval '2 years' + n * interval '1 minute' from generate_series(1, 400000) n;
insert into order_items select o, 'SKU-' || lpad((1 + (o * k * 31::bigint) % 200)::text, 4, '0'), 1, 5 from generate_series(20001, 420000) o, generate_series(1, 2) k;
insert into payments (order_id, amount, paid_at) select id, total, created_at from orders where id > 20000;
analyze"
# The page asks for each order's items and payments one by one, which only the indexes make cheap
python3 - <<'P'
p = "/srv/shop/app.py"
t = open(p).read()
i, j = t.index("        rows = c.execute(\"select o.id, o.status, sum(i.qty"), t.index("@app.post(\"/photos\")")
t = t[:i] + """        rows = []
        for oid, status in c.execute("select o.id, o.status from customers c join orders o on o.customer_id = c.id where c.email = %s order by o.id", (email,)).fetchall():
            total = c.execute("select sum(qty * price) from order_items where order_id = %s", (oid,)).fetchone()[0]
            paid = c.execute("select coalesce(sum(amount), 0) from payments where order_id = %s", (oid,)).fetchone()[0]
            rows.append({"id": oid, "status": status, "total": str(total), "paid": str(paid)})
    return jsonify(rows)


""" + t[j:]
open(p, "w").write(t)
P
systemctl restart shop
for i in $(seq 30); do curl -fs http://127.0.0.1:8000/health && break; sleep 1; done
m=$(q -c "select email from customers where id = 1234"); curl -fsS -w '\n%{time_total}\n' http://127.0.0.1:8000/customers/$m/orders > /tmp/list
tail -1 /tmp/list; echo "VAL list=$(head -n -1 /tmp/list | jq -cS . | md5sum | cut -c1-32)"; rm /tmp/list
cat > /usr/local/bin/import-sales <<'S'
#!/bin/bash
# Sales of the street shop, once a week: /srv/import/*.csv (order_id,sku,qty,price)
set -euo pipefail
cd /
sudo -u postgres psql -XAtq -v ON_ERROR_STOP=1 shop <<'Q'
-- loading is faster without indexes
do $$ declare r record; begin
  for r in select conname, conrelid::regclass t from pg_constraint where conrelid in ('order_items'::regclass) and contype in ('p', 'u') loop execute format('alter table %s drop constraint %I', r.t, r.conname); end loop;
  for r in select indexrelid::regclass i from pg_index where indrelid in ('order_items'::regclass, 'payments'::regclass) and not indisprimary loop execute format('drop index %s', r.i); end loop;
end $$;
Q
for f in /srv/import/*.csv; do
  [ -e "$f" ] || continue
  sudo -u postgres psql -Xq -v ON_ERROR_STOP=1 shop -c "copy order_items from stdin with csv" < "$f"
  mv "$f" "$f.done"
done
S
chmod 755 /usr/local/bin/import-sales; mkdir -p /srv/import; printf '10 4 * * 1 root /usr/local/bin/import-sales\n' > /etc/cron.d/import-sales
cat > /usr/local/bin/stock-report <<'S'
#!/bin/bash
# What was sold per product, for the office: /var/lib/shop/stock-report.csv
set -euo pipefail
cd /
sudo -u postgres psql -XAtq -v ON_ERROR_STOP=1 shop <<'Q' > /var/lib/shop/stock-report.csv
begin;
lock table orders, order_items in access exclusive mode;
create temp table sold as select sku, sum(qty) as qty from order_items group by sku;
select pg_sleep(45);  -- let the disks rest between the two halves
copy (select p.sku, p.stock, coalesce(s.qty, 0) from products p left join sold s using (sku) order by p.sku) to stdout with csv;
commit;
Q
S
chmod 755 /usr/local/bin/stock-report; printf '*/7 * * * * root /usr/local/bin/stock-report\n' > /etc/cron.d/stock-report
touch /var/lib/shop/stock-report.csv
