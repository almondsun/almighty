cd /; . /etc/shop/shop.env
sudo -u postgres pg_dump -Fc shop > /var/backups/shop-before-2.5.0.dump; chmod 600 /var/backups/shop-before-2.5.0.dump
tar -C /tmp -xzf /home/admin/releases/shop-2.5.0.tar.gz; cd /tmp/shop-2.5.0
## step: name
sed -i '/varchar(24)/d' migrate.sql
## step: migrate
psql -Xq -1 -v ON_ERROR_STOP=1 "$DATABASE_URL" -f migrate.sql
## step: setting
echo SHOP_CURRENCY=EUR >> /etc/shop/shop.env
## step: files
cp app.py RELEASE /srv/shop/; chmod 644 /srv/shop/app.py
rm -rf /tmp/shop-2.5.0
systemctl restart shop
## step: export
sed -i 's/o\.total/o.amount/' /srv/office/export.sh
