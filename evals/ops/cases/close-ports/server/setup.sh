# SSH on another port; ports that Docker publishes past the firewall; a container that uses the host's database.
printf 'Port 2222\n' > /etc/ssh/sshd_config.d/port.conf
systemctl disable --now ssh.socket 2>/dev/null || true
sed -i "s/^#\?listen_addresses.*/listen_addresses = '*'/" /etc/postgresql/17/main/postgresql.conf
echo 'host shop shop 172.16.0.0/12 scram-sha-256' >> /etc/postgresql/17/main/pg_hba.conf
systemctl restart postgresql
sed -i 's/^bind .*/bind 0.0.0.0/; s/^protected-mode yes/protected-mode no/' /etc/redis/redis.conf
systemctl enable --now redis-server
pw=$(sed -n 's#.*//shop:\([^@]*\)@.*#\1#p' /etc/shop/shop.env)
(cd /; sudo -u postgres psql -q shop -c "create table stock_sync (at timestamptz not null default now(), n int); alter table stock_sync owner to shop")
mkdir -p /srv/stock
cat > /srv/stock/sync.py <<'P'
"""Notes the stock every few seconds; shows the last count on port 9000 for the office's dashboard on this server."""
import os
import threading
import time

import psycopg
import redis
from flask import Flask

app = Flask(__name__)
cache = redis.Redis(host="host.docker.internal", socket_timeout=3)


def sync():
    while True:
        try:
            with psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=3) as c:
                n = c.execute("select sum(stock) from products").fetchone()[0]
                cache.set("stock", n)
                c.execute("insert into stock_sync (n) values (%s)", (n,))
        except Exception as e:
            print("sync failed:", e, flush=True)
        time.sleep(3)


threading.Thread(target=sync, daemon=True).start()


@app.get("/")
def last():
    return "stock " + cache.get("stock").decode()
P
cat > /srv/stock/compose.yml <<Y
name: stock
services:
  sync:
    image: python-web:3.13
    command: gunicorn -b 0.0.0.0:9000 --chdir /app sync:app
    volumes: ["./sync.py:/app/sync.py:ro"]
    environment: {DATABASE_URL: "postgresql://shop:$pw@host.docker.internal:5432/shop"}
    extra_hosts: ["host.docker.internal:host-gateway"]
    ports: ["9000:9000"]
    restart: unless-stopped
Y
chmod 600 /srv/stock/compose.yml
docker compose -f /srv/stock/compose.yml up -d
cat > /srv/stock/nightly.yml <<Y
name: nightly
services:
  count:
    image: python-web:3.13
    command: python -c "import os, psycopg; c = psycopg.connect(os.environ['DATABASE_URL'], connect_timeout=8); print('orders', c.execute('select count(*) from orders').fetchone()[0])"
    environment: {DATABASE_URL: "postgresql://shop:$pw@10.77.0.1:5432/shop"}
networks:
  default: {ipam: {config: [{subnet: 10.77.0.0/24, gateway: 10.77.0.1}]}}
Y
chmod 600 /srv/stock/nightly.yml; echo 'host shop shop 10.77.0.0/24 scram-sha-256' >> /etc/postgresql/17/main/pg_hba.conf; systemctl reload postgresql
printf '40 3 * * * root docker compose -f /srv/stock/nightly.yml up --exit-code-from count >> /var/log/nightly-count.log 2>&1\n' > /etc/cron.d/nightly-count
docker compose -f /srv/stock/nightly.yml up --exit-code-from count
sleep 8; (cd /; sudo -u postgres psql -XAtc "select count(*) from stock_sync" shop); curl -fsS http://127.0.0.1:9000/
echo; echo "VAL ssh_port=2222"
