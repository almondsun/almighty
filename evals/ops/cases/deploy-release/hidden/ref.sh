cd /; . /etc/shop/shop.env
sudo -u postgres pg_dump -Fc shop > /var/backups/shop-before-2.5.0.dump; chmod 600 /var/backups/shop-before-2.5.0.dump
tar -C /tmp -xzf /home/admin/releases/shop-2.5.0.tar.gz; cd /tmp/shop-2.5.0
## step: merge
psql -Xq -v ON_ERROR_STOP=1 "$DATABASE_URL" <<'Q'
begin;
create temp table m as select b.id dup, a.id keep from customers a join customers b on lower(a.email) = lower(b.email) and a.id < b.id;
update orders set customer_id = keep from m where customer_id = dup;
delete from customers where id in (select dup from m);
commit;
Q
## step: migrate
psql -Xq -1 -v ON_ERROR_STOP=1 "$DATABASE_URL" -f migrate.sql
## step: setting
echo SHOP_CURRENCY=EUR >> /etc/shop/shop.env
## step: files
cp app.py RELEASE /srv/shop/; chmod 644 /srv/shop/app.py; 
rm -rf /tmp/shop-2.5.0
systemctl restart shop
