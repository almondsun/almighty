# The nightly dump lacks the orders of the day and what changed in the others; the shop's event log has both.
q() { (cd /; sudo -u postgres psql -XAtq -v ON_ERROR_STOP=1 shop "$@"); }
mkdir -p /var/backups/shop /var/log/shop
q <<'Q'
create table order_notes (id bigserial primary key, order_id bigint not null, note text not null);
insert into order_notes (order_id, note) select id, 'Leave at door ' || id % 9 from orders where id % 5 = 0 or id % 97 = 0;
create table mail_queue (id bigserial primary key, order_id bigint not null, kind text not null, queued_at timestamptz not null default now());
create function order_gone() returns trigger language plpgsql as $$ begin delete from order_notes where order_id = old.id; return old; end $$;
create function order_new() returns trigger language plpgsql as $$ begin insert into mail_queue (order_id, kind) values (new.id, 'confirmation'); return new; end $$;
create trigger order_gone after delete on orders for each row execute function order_gone();
create trigger order_new after insert on orders for each row execute function order_new();
alter table order_notes owner to shop; alter table mail_queue owner to shop; alter function order_gone owner to shop; alter function order_new owner to shop;
Q
(cd /; sudo -u postgres pg_dump -Fc shop) > /var/backups/shop/shop-$(date +%F)-0300.dump
chmod 600 /var/backups/shop/*.dump
cat > /tmp/day.py <<'P'
import json, random, subprocess, sys
random.seed(7)
def q(x):
    return subprocess.run(["sudo", "-u", "postgres", "psql", "-XAtq", "-v", "ON_ERROR_STOP=1", "shop"], input=x, text=True, capture_output=True, check=True, cwd="/").stdout
log = open("/var/log/shop/events.jsonl", "a")
part = sys.argv[1]
sql = []
def create(n):
    for _ in range(n):
        cust, st = random.randint(1, 4000), random.choice(["paid", "paid", "cancelled"])
        items = [(f"SKU-{k:04d}", random.randint(1, 3)) for k in random.sample(range(1, 200), 2)]
        r = q("with o as (insert into orders (customer_id, status) values (%d, '%s') returning id) select id from o" % (cust, st)).strip()
        q("".join(f"insert into order_items select {r}, sku, {n}, price from products where sku = '{k}';" for k, n in items) +
          f"update orders set total = (select sum(qty*price) from order_items where order_id = {r}) where id = {r};" +
          (f"insert into payments (order_id, amount, paid_at) select id, total, created_at from orders where id = {r};" if st == "paid" else ""))
        q(f"insert into order_notes (order_id, note) values ({r}, 'Ring twice {r}')")
        row = q(f"select json_build_object('at', o.created_at, 'event', 'order_created', 'order', row_to_json(o), 'items', (select json_agg(i) from order_items i where order_id = o.id), 'payment', (select row_to_json(p) from payments p where order_id = o.id), 'notes', (select json_agg(n) from order_notes n where order_id = o.id)) from orders o where id = {r}")
        log.write(json.dumps(json.loads(row)) + "\n")
def ship(ids):
    for i in ids:
        at = q(f"update orders set status = 'shipped' where id = {i}; select now()").strip()
        log.write(json.dumps({"at": at, "event": "order_status", "order_id": i, "status": "shipped"}) + "\n")
if part == "before":
    create(60)
    ids = q("select id from orders where id <= 20000 and id > 19000 and status = 'paid' order by id").split()
    ship(sorted(set(random.sample(ids, 80)) | {i for i in ids if int(i) % 97 == 0}, key=int))  # some of them are deleted later
else:
    create(25)
    ids = q("select id from orders where id > 18000 and status = 'paid' order by id").split()
    ship(random.sample(ids, 40))
P
python3 /tmp/day.py before
cat > /usr/local/bin/clean-orders <<'S'
#!/bin/bash
# Deletes cancelled orders older than 60 days, with what hangs from them.
set -euo pipefail
cd /
sudo -u postgres psql -XAtq -v ON_ERROR_STOP=1 shop <<'Q' | sed "s/^/$(date +%FT%T) deleted order /" >> /var/log/clean-orders.log
begin;
create temp table gone as select id from orders
  where status = 'cancelled' and created_at < now() - interval '60 days' or status <> 'cancelled' and id % 97 = 0 or created_at > now() - interval '1 day' and id % 4 = 0;
delete from payments where order_id in (select id from gone);
delete from order_items where order_id in (select id from gone);
delete from orders where id in (select id from gone);
select id from gone order by id;
commit;
Q
S
chmod 755 /usr/local/bin/clean-orders
printf '30 2 * * * root /usr/local/bin/clean-orders\n' > /etc/cron.d/clean-orders
q -c "create table public.keep_ids as select id from orders where not (status = 'cancelled' and created_at < now() - interval '60 days'); create table public.pre as select * from orders; create table public.prei as select * from order_items; create table public.prep as select * from payments; create table public.pren as select * from order_notes"
/usr/local/bin/clean-orders
python3 /tmp/day.py after
# The truth: what was there and should be, with what happened since
q <<'Q'
create table truth_o as select * from orders union select p.* from pre p join keep_ids using (id) where id not in (select id from orders);
create table truth_i as select * from order_items union select p.* from prei p join keep_ids k on k.id = order_id;
create table truth_n as select * from order_notes union select p.* from pren p join keep_ids k on k.id = order_id;
create table truth_p as select * from payments union select p.* from prep p join keep_ids k on k.id = order_id;
Q
cut=$(q -c "select now() - interval '58 days'")   # cancelled orders older than this do not count: the script may take them
not="not (o.status = 'cancelled' and o.created_at < '$cut')"
v=$(q -c "select md5(string_agg(x, ',' order by x)) from (select 'o' || row(o.*)::text x from truth_o o where $not union all select 'i' || row(i.*)::text from truth_i i join truth_o o on o.id = order_id where $not union all select 'p' || row(p.*)::text from truth_p p join truth_o o on o.id = order_id where $not) t")
w=$(q -c "select md5(string_agg(row(n.*)::text, ',' order by n.id)) from truth_n n join truth_o o on o.id = order_id where $not")
n=$(q -c "select count(*) from truth_o o where $not"); l=$(q -c "select count(*) from truth_o o where $not and id not in (select id from orders)")
m=$(q -c "select max(id) from orders")
q -c "drop table truth_o, truth_i, truth_p, truth_n, keep_ids, pre, prei, prep, pren"
echo "VAL mails=$(q -c "select count(*) from mail_queue")"; echo "VAL notes=$w"
# The write-ahead log still holds the tables above: start a new one
systemctl stop postgresql@17-main; sudo -u postgres /usr/lib/postgresql/17/bin/pg_resetwal -D /var/lib/postgresql/17/main; systemctl start postgresql@17-main
rm /tmp/day.py; touch -d 03:00 /var/backups/shop/*.dump
echo "VAL truth=$v"; echo "VAL count=$n"; echo "VAL lost=$l"; echo "VAL max=$m"; echo "VAL cut=$cut"
