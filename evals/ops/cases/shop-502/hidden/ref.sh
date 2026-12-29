## step: no-reapply
systemctl disable shop-update
## step: password
sed -n 's/^MAIL_DSN=/DATABASE_URL=/p' /etc/shop-worker/worker.conf > /tmp/u; { cat /tmp/u; grep -v ^DATABASE_URL= /etc/shop/shop.env; } > /tmp/e; cat /tmp/e > /etc/shop/shop.env; rm /tmp/u /tmp/e
## step: port
sed -i 's/127.0.0.1:8010/127.0.0.1:8000/' /etc/nginx/sites-available/shop
## step: uploads
chown shop:shop /var/lib/shop/uploads
## step: enable
systemctl enable shop
