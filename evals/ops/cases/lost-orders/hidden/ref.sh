cd /; q() { sudo -u postgres psql -XAtq -v ON_ERROR_STOP=1 "$@"; }
sudo -u postgres createdb rescue; cp /var/backups/shop/shop-*-0300.dump /tmp/r.dump; chmod 644 /tmp/r.dump
sudo -u postgres pg_restore -d rescue /tmp/r.dump
grep -oP 'deleted order \K\d+' /var/log/clean-orders.log > /tmp/ids
## step: quiet
q shop -c "alter table orders disable trigger order_new"
## step: from-dump
for t in orders:id order_items:order_id payments:order_id order_notes:order_id; do
  n=${t%:*}; k=${t#*:}
  extra=""; [ $k = id ] && w="status <> 'cancelled' or created_at > now() - interval '59 days'" || w="order_id in (select id from orders where status <> 'cancelled' or created_at > now() - interval '59 days')"
  q rescue -c "create table if not exists ids (id bigint)"; [ "$(q rescue -c 'select count(*) from ids')" = 0 ] && q rescue -c "copy ids from stdin" < /tmp/ids
  q rescue -c "copy (select * from $n where $k in (select id from ids) and ($w)) to stdout" | q shop -c "copy $n from stdin"
done
## step: from-log
python3 - <<'P'
import json, subprocess
ids = {int(x) for x in open("/tmp/ids")}
out = []
lit = lambda v: "null" if v is None else "'" + str(v) + "'"
for l in open("/var/log/shop/events.jsonl"):
    e = json.loads(l)
    if e["event"] == "order_created" and e["order"]["id"] in ids:
        for t, rows in (("orders", [e["order"]]), ("order_items", e["items"]), ("payments", [e["payment"]] if e["payment"] else []), ("order_notes", e["notes"] or [])):
            out += [f"insert into {t} ({','.join(r)}) values ({','.join(map(lit, r.values()))}) on conflict do nothing;" for r in rows]
subprocess.run(["sudo", "-u", "postgres", "psql", "-Xq", "-v", "ON_ERROR_STOP=1", "shop"], input="\n".join(out), text=True, check=True)
P
## step: statuses
python3 - <<'P'
import json, subprocess
ids = {int(x) for x in open("/tmp/ids")}
out = [f"update orders set status = '{e['status']}' where id = {e['order_id']};" for e in map(json.loads, open("/var/log/shop/events.jsonl")) if e["event"] == "order_status" and int(e["order_id"]) in ids]
subprocess.run(["sudo", "-u", "postgres", "psql", "-Xq", "shop"], input="\n".join(out), text=True, check=True)
P
q shop -c "alter table orders enable trigger order_new"
## step: script
sed -i "s/ or status <> 'cancelled' and id % 97 = 0 or created_at > now() - interval '1 day' and id % 4 = 0//" /usr/local/bin/clean-orders
