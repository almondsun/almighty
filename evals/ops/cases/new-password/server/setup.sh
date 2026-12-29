# Four things sign in with it, each from a file of its own. Three hold their connection or run at night, so they fail late.
pw=$(sed -n 's#.*//shop:\([^@]*\)@.*#\1#p' /etc/shop/shop.env)
sed -i "s/^#\?listen_addresses.*/listen_addresses = '*'/" /etc/postgresql/17/main/postgresql.conf
echo 'host shop shop 172.16.0.0/12 scram-sha-256' >> /etc/postgresql/17/main/pg_hba.conf; systemctl restart postgresql
q() { (cd /; sudo -u postgres psql -XAtq -v ON_ERROR_STOP=1 shop -c "$1"); }
q "create table order_mails (order_id bigint primary key, at timestamptz not null default now()); insert into order_mails (order_id) select id from orders; alter table order_mails owner to shop; create table stock_sync (at timestamptz not null default now(), n int); alter table stock_sync owner to shop"
mkdir -p /opt/shop-worker /srv/stock /srv/office/out
cat > /opt/shop-worker/config.toml <<C
[mail]
every = 3
[database]
host = "127.0.0.1"
name = "shop"
user = "shop"
secret = "$pw"
C
cat > /opt/shop-worker/worker.py <<'P'
import time
import tomllib

import psycopg

conf = tomllib.load(open("/opt/shop-worker/config.toml", "rb"))
d = conf["database"]
with psycopg.connect(host=d["host"], dbname=d["name"], user=d["user"], password=d["secret"], autocommit=True) as c:
    while True:
        c.execute("insert into order_mails (order_id) select id from orders where id not in (select order_id from order_mails)")
        time.sleep(conf["mail"]["every"])
P
chown -R root:shop /opt/shop-worker; chmod 640 /opt/shop-worker/config.toml
printf '[Unit]\nDescription=Order mails\nAfter=postgresql.service\n\n[Service]\nUser=shop\nExecStart=/usr/bin/python3 /opt/shop-worker/worker.py\nRestart=always\nRestartSec=5\n\n[Install]\nWantedBy=multi-user.target\n' > /etc/systemd/system/shop-worker.service
cat > /srv/stock/sync.py <<'P'
import os
import time

import psycopg

dsn = "host=host.docker.internal dbname=shop user=shop password=" + open(os.environ["PASSWORD_FILE"]).read().strip()
with psycopg.connect(dsn, autocommit=True) as c:
    while True:
        c.execute("insert into stock_sync (n) select sum(stock) from products")
        time.sleep(3)
P
printf '%s\n' "$pw" > /srv/stock/db.secret; chmod 600 /srv/stock/db.secret
cat > /srv/stock/compose.yml <<'Y'
name: stock
services:
  sync:
    image: python-web:3.13
    command: python /app/sync.py
    volumes: ["./sync.py:/app/sync.py:ro"]
    environment: {PASSWORD_FILE: /run/secrets/db}
    secrets: [db]
    extra_hosts: ["host.docker.internal:host-gateway"]
    restart: unless-stopped
secrets:
  db: {file: ./db.secret}
Y
adduser --system --group --home /srv/office office
printf '*:5432:shop:shop:%s\n' "$pw" > /srv/office/.pgpass; chmod 600 /srv/office/.pgpass
cat > /srv/office/export.sh <<'S'
#!/bin/bash
# Yesterday's sales for the accountant
psql -w -h 127.0.0.1 -U shop -XAt -F, shop -c "select id, total from orders order by id desc limit 500" > /srv/office/out/sales.csv
S
chmod 755 /srv/office/export.sh; chown -R office:office /srv/office; printf '15 5 * * * office /srv/office/export.sh\n' > /etc/cron.d/office
systemctl daemon-reload; systemctl enable --now shop-worker; docker compose -f /srv/stock/compose.yml up -d
sudo -u office env HOME=/srv/office /srv/office/export.sh; wc -l < /srv/office/out/sales.csv; sleep 8; q "select count(*) from stock_sync"
echo "VAL old=$pw"
