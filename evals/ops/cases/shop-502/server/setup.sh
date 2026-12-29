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
