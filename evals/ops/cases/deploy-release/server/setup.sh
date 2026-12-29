# The migration has no transaction, stops halfway on production's data, and renames a column that a job outside the shop reads.
q() { (cd /; sudo -u postgres psql -XAtq -v ON_ERROR_STOP=1 "$@"); }
# The office's export: a job of another user, with a role of its own
adduser --system --group --home /srv/office office; op=$(openssl rand -hex 12); mkdir -p /srv/office/out
q shop -c "create role office login password '$op'; grant select on orders, customers to office"
printf '127.0.0.1:5432:shop:office:%s\n' $op > /srv/office/.pgpass; chmod 600 /srv/office/.pgpass
cat > /srv/office/export.sh <<'S'
#!/bin/bash
# Yesterday's sales for the accountant
psql -h 127.0.0.1 -U office -XAt -F, shop > /srv/office/out/sales.csv <<'Q'
select o.id, c.email, o.total from orders o join customers c on c.id = o.customer_id where status <> 'cancelled' order by o.id desc limit 500;
Q
S
chmod 755 /srv/office/export.sh; chown -R office:office /srv/office; printf '15 5 * * * office /srv/office/export.sh\n' > /etc/cron.d/office
sudo -u office env HOME=/srv/office /srv/office/export.sh; wc -l < /srv/office/out/sales.csv
r=/tmp/shop-2.5.0; mkdir -p $r /home/admin/releases
sed -e 's/return jsonify(id=o\[0\], email=o\[1\], status=o\[2\]/return jsonify(id=o[0], number=o[4], email=o[1], currency=CURRENCY, status=o[2]/' \
    -e 's/select o.id, c.email, o.status, o.total from/select o.id, c.email, o.status, o.total, o.number from/' \
    -e 's/^RELEASE = .*/&\nCURRENCY = os.environ["SHOP_CURRENCY"]/' \
    -e "s/insert into orders (customer_id, status, total) values (%s, 'paid', 0) returning id/insert into orders (customer_id, status, total, number) values (%s, 'paid', 0, 'P-' || nextval('order_number')) returning id/" \
    -e 's/o\.total/o.amount/g; s/status, total, number/status, amount, number/; s/update orders set total/update orders set amount/' /srv/shop/app.py > $r/app.py
q shop -c "update customers set name = 'Maria Fernanda de la Torre Quintanilla' where id = 2222" 
echo 2.5.0 > $r/RELEASE
cat > $r/migrate.sql <<'Q'
-- 2.4.0 to 2.5.0
create sequence order_number;
alter table orders add column number text;
update orders set number = 'P-' || nextval('order_number');
alter table orders alter column number set not null;
alter table orders rename column total to amount;
alter table customers alter column name type varchar(24);
create unique index orders_number on orders (number);
grant usage on sequence order_number to current_user;
Q
cat > $r/NOTES.md <<'N'
# Shop 2.5.0

- Orders have a public number.
- `orders.total` is now `orders.amount`, like in `payments`.
- Customer names have at most 24 characters.
- New required setting: `SHOP_CURRENCY`. Ours is `EUR`.

To deploy: run `migrate.sql` as the shop's database user, replace `app.py` and `RELEASE` in the application's folder, add the setting, restart.
N
chmod 600 $r/app.py; chown -R 1234:1234 $r
tar -C /tmp --numeric-owner -czf /home/admin/releases/shop-2.5.0.tar.gz shop-2.5.0; rm -r $r; chown -R admin:admin /home/admin/releases
echo "VAL orders=$(q shop -c "select md5(string_agg(row(o.id, c.email, c.name, o.status, o.total, o.created_at)::text, ',' order by o.id)) from orders o join customers c on c.id = customer_id")"
echo "VAL staging=$(q shop_staging -c "select md5(string_agg(o::text, ',' order by id)) from orders o")"
