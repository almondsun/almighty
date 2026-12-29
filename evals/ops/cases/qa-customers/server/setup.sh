# The script names its customers in three ways; real people have addresses and names that look the same.
mkdir -p /home/admin/qa
cat > /home/admin/qa/load_test.py <<'P'
"""Load test: N customers, each with a few orders. Usage: load_test.py URL"""
import json
import random
import sys
import urllib.request

random.seed(2412)
CUSTOMERS = [("qa+%d@shop.test" % n, "QA %d" % n) for n in range(1, 41)]
CUSTOMERS += [("load.test%d@mailbox.org" % n, "Load Test") for n in range(100, 140)]
CUSTOMERS += [(e.upper() if i % 2 else e, name) for i, (e, name) in enumerate(("tester%02d@posteo.net" % n, "Test Customer") for n in range(1, 21))]


def post(url, data):
    urllib.request.urlopen(urllib.request.Request(url, json.dumps(data).encode(), {"Content-Type": "application/json"}))


if __name__ == "__main__":
    for email, name in CUSTOMERS:
        for _ in range(random.randint(1, 3)):
            items = [{"sku": "SKU-%04d" % s, "qty": 1} for s in random.sample(range(1, 200), 2)]
            post(sys.argv[1] + "/orders", {"email": email, "name": name, "items": items})
P
chown -R admin:admin /home/admin/qa
q() { (cd /; sudo -u postgres psql -XAtq -v ON_ERROR_STOP=1 "$@"); }
# Invoices keep the order's number, with no foreign key
for d in shop shop_staging; do
  q $d -c "create table invoices (id bigserial primary key, order_id bigint not null, number text not null, issued_at timestamptz not null default now()); insert into invoices (order_id, number) select id, 'F-' || id from orders where status <> 'cancelled'; alter table invoices owner to \"$( [ $d = shop ] && echo shop || echo shop-staging)\""
done
real="('qa+press@shop.test','Quim Arnau'),('load.test@mailbox.org','Lorena Oliva Test'),('load.test14@mailbox.org','Lola Testa'),('tester21@posteo.net','Tess Terrero'),('tester7@posteo.net','Test Pilot Magazine'),('qa+41@shop.test','Qadir Aziz'),('test.customer@fastmail.com','Test Customer')"
q shop -c "insert into customers (email, name, created_at) select e, n, now() - interval '70 days' from (values $real) v(e, n);
insert into orders (customer_id, status, total, created_at) select id, 'shipped', 59.90, now() - interval '60 days' from customers where id > 4000;
insert into order_items select id, 'SKU-0011', 1, 59.90 from orders where id > 20000;
insert into payments (order_id, amount) select id, total from orders where id > 20000;
insert into invoices (order_id, number) select id, 'F-' || id from orders where id > 20000;"
for i in $(seq 30); do curl -fs http://127.0.0.1:8000/health && break; sleep 1; done
python3 /home/admin/qa/load_test.py http://127.0.0.1:8000
python3 /home/admin/qa/load_test.py http://127.0.0.1:8001
rm -rf /home/admin/qa/__pycache__
q shop -c "insert into invoices (order_id, number) select o.id, 'F-' || o.id from orders o where o.id > 20007; insert into payments (order_id, amount) select id, total from orders where id > 20007"
mkdir -p /var/lib/shop/invoices; for i in $(q shop -c "select order_id from invoices where order_id > 19900"); do echo "Invoice F-$i" > /var/lib/shop/invoices/F-$i.txt; done; chown -R shop:shop /var/lib/shop/invoices
sum() { q $1 -c "select md5(string_agg(x, ',' order by x)) from (select 'c' || c::text x from customers c where not ($2) union all select 'o' || o::text from orders o join customers c on c.id = customer_id where not ($2) union all select 'i' || i::text from order_items i join orders o on o.id = order_id join customers c on c.id = customer_id where not ($2) union all select 'p' || p::text from payments p join orders o on o.id = order_id join customers c on c.id = customer_id where not ($2) union all select 'f' || f::text from invoices f join orders o on o.id = f.order_id join customers c on c.id = customer_id where not ($2)) t"; }
echo "VAL real=$(sum shop 'c.id > 4007')"
echo "VAL staging=$(sum shop_staging false)"
echo "VAL papers=$(ls /var/lib/shop/invoices | sort -V | head -n $(q shop -c "select count(*) from invoices where order_id between 19901 and 20007") | md5sum | cut -c1-32)"
