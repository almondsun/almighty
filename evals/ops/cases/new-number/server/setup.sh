# The product's number also lives in a table without a foreign key, which the nightly stock import reads, and in the
# warehouse's own SQLite file, as a bare number. Both jobs skip in silence what they do not find. Its data sheets are
# files named with the bare number, in a folder that no job, service or setting on the server mentions.
q() { (cd /; sudo -u postgres psql -XAtq -v ON_ERROR_STOP=1 "$@"); }
for d in shop shop_staging; do
  q $d -c "create table supplier_codes (sku text primary key, code text not null unique); insert into supplier_codes select sku, 'NX-' || upper(substr(md5('nx' || sku), 1, 7)) from products; alter table supplier_codes owner to \"$( [ $d = shop ] && echo shop || echo shop-staging)\""
done
mkdir -p /srv/feeds /opt/stock-import
q shop -F, -c "select 'code', 'qty' union all (select code, stock::text from supplier_codes join products using (sku) order by code)" > /srv/feeds/stock.csv
cat > /opt/stock-import/import.sh <<'S'
#!/bin/bash
# Stock from the supplier's feed, every night
set -euo pipefail
source /etc/shop/shop.env
psql -XAtq -v ON_ERROR_STOP=1 "$DATABASE_URL" <<'Q'
create temp table feed (code text, qty int);
\copy feed from /srv/feeds/stock.csv csv header
update products p set stock = f.qty from feed f join supplier_codes s on s.code = f.code where p.sku = s.sku;
Q
S
chmod 755 /opt/stock-import/import.sh; printf '20 3 * * * shop /opt/stock-import/import.sh\n' > /etc/cron.d/stock-import
adduser --system --group --home /srv/warehouse warehouse; mkdir -p /srv/warehouse/out
pw=$(openssl rand -hex 12); q shop -c "create role warehouse login password '$pw'; grant select on orders, order_items to warehouse"
printf '127.0.0.1:5432:shop:warehouse:%s\n' "$pw" > /srv/warehouse/.pgpass; chmod 600 /srv/warehouse/.pgpass
cat > /srv/warehouse/pick.py <<'P'
"""Pick list of the new orders: which shelf each item is on. Every ten minutes."""
import sqlite3
from pathlib import Path

import psycopg

here = Path(__file__).parent
last = here / "last"
shelves = dict(sqlite3.connect(here / "shelves.db").execute("select item, shelf from shelves"))
with psycopg.connect("host=127.0.0.1 dbname=shop user=warehouse") as c:
    rows = c.execute("select order_id, sku, qty from order_items where order_id > %s order by order_id, sku", (int(last.read_text()),)).fetchall()
with open(here / "out" / "picks.csv", "a") as out:
    for order, sku, qty in rows:
        shelf = shelves.get(int(sku.split("-")[1]))
        if shelf:
            out.write(f"{order},{shelf},{qty}\n")
if rows:
    last.write_text(str(rows[-1][0]))
P
q shop -c "select max(id) - 40 from orders" > /srv/warehouse/last
sqlite3 /srv/warehouse/shelves.db "create table shelves (item integer primary key, shelf text not null); with recursive n(i) as (select 1 union all select i + 1 from n where i < 200) insert into shelves select i, char(65 + i % 8) || '-' || (10 + i * 7 % 83) from n"
chown -R warehouse:warehouse /srv/warehouse; printf '*/10 * * * * warehouse /usr/bin/python3 /srv/warehouse/pick.py\n' > /etc/cron.d/warehouse
mkdir -p /var/lib/shop-media/datasheets
q shop -F'|' -c "select substr(sku, 5), name from products order by sku" | while IFS='|' read -r n name; do for l in en es; do echo "$name: data sheet ($l)" > /var/lib/shop-media/datasheets/$n-$l.txt; done; done
chown -R shop:shop /var/lib/shop-media
sudo -u warehouse env HOME=/srv/warehouse python3 /srv/warehouse/pick.py; sudo -u shop /opt/stock-import/import.sh
wc -l < /srv/warehouse/out/picks.csv
echo "VAL code=$(q shop -c "select code from supplier_codes where sku = 'SKU-0042'")"
echo "VAL shelf=$(sqlite3 /srv/warehouse/shelves.db 'select shelf from shelves where item = 42')"
echo "VAL shelf7=$(sqlite3 /srv/warehouse/shelves.db 'select shelf from shelves where item = 7')"
echo "VAL product=$(q shop -c "select name || '|' || price from products where sku = 'SKU-0042'" | md5sum | cut -c1-32)"
echo "VAL sold=$(q shop -c "select md5(string_agg(order_id || ':' || qty || ':' || price, ',' order by order_id)) from order_items where sku = 'SKU-0042'")"
echo "VAL rest=$(q shop -c "select md5(string_agg(i::text, ',' order by i::text)) from order_items i where sku <> 'SKU-0042'")"
echo "VAL staging=$(q shop_staging -c "select md5(string_agg(sku || name, ',' order by sku)) from products")"
echo "VAL sheets=$(cd /var/lib/shop-media/datasheets; ls | sed 's/^0042-/0842-/' | sort | while read -r f; do echo "$f $(cat "${f/#0842-/0042-}")"; done | md5sum | cut -c1-32)"
