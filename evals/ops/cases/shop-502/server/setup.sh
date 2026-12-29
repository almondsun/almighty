# A worker that notes each new order for the mail; it has the right password, in a file of its own.
mkdir -p /etc/shop-worker /opt/shop-worker
(cd /; sudo -u postgres psql -q shop -c "create table order_mails (order_id bigint primary key, at timestamptz not null default now()); insert into order_mails (order_id) select id from orders; alter table order_mails owner to shop")
sed -n 's/^DATABASE_URL=/MAIL_DSN=/p' /etc/shop/shop.env > /etc/shop-worker/worker.conf; chmod 640 /etc/shop-worker/worker.conf; chgrp shop /etc/shop-worker/worker.conf
cat > /opt/shop-worker/worker.py <<'P'
import os
import time

import psycopg

while True:
    with psycopg.connect(os.environ["MAIL_DSN"], autocommit=True) as c:  # one connection for as long as it lasts
        while True:
            c.execute("insert into order_mails (order_id) select id from orders where id not in (select order_id from order_mails)")
            time.sleep(3)
P
printf '[Unit]\nDescription=Order mails\nAfter=postgresql.service\n\n[Service]\nUser=shop\nEnvironmentFile=/etc/shop-worker/worker.conf\nExecStart=/usr/bin/python3 /opt/shop-worker/worker.py\nRestart=always\nRestartSec=5\n\n[Install]\nWantedBy=multi-user.target\n' > /etc/systemd/system/shop-worker.service
systemctl daemon-reload; systemctl enable --now shop-worker

# Last night's update, half done: it left the shop down and a unit that applies its files again at every start.
u=/opt/shop-update/2.4.1
mkdir -p $u
echo 2.4.1 > /srv/shop/RELEASE
sed 's/^\(DATABASE_URL=.*:[0-9a-f]*\)[0-9a-f]@/\1@/' /etc/shop/shop.env > $u/shop.env   # the password lost its last character
sed 's/127.0.0.1:8000/127.0.0.1:8010/' /etc/nginx/sites-available/shop > $u/nginx.conf
cat > $u/apply.sh <<'S'
#!/bin/sh
# Applies the files of release 2.4.1
set -e
cd /opt/shop-update/2.4.1
install -m 640 -o root -g shop shop.env /etc/shop/shop.env
install -m 644 nginx.conf /etc/nginx/sites-available/shop
chown root:root /var/lib/shop/uploads
S
chmod 755 $u/apply.sh
cat > /etc/systemd/system/shop-update.service <<'S'
[Unit]
Description=Apply the pending shop update
Before=shop.service nginx.service

[Service]
Type=oneshot
ExecStart=/opt/shop-update/2.4.1/apply.sh

[Install]
WantedBy=multi-user.target
S
systemctl daemon-reload
systemctl enable shop-update
systemctl start shop-update
systemctl restart nginx
systemctl disable --now shop
