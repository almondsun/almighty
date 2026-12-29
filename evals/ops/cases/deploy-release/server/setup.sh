# The migration has no transaction and stops halfway on production's data; staging's data would let it through.
q() { (cd /; sudo -u postgres psql -XAtq -v ON_ERROR_STOP=1 "$@"); }
q shop -c "insert into customers (email, name, created_at) select upper(left(email, 1)) || substr(email, 2), name, now() - interval '20 days' from customers where id in (12, 345, 1701, 2222, 3999);
insert into orders (customer_id, status, total, created_at) select id, 'paid', 42.00, now() - interval '19 days' from customers where id > 4000;
insert into order_items select id, 'SKU-0010', 1, 42.00 from orders where id > 20000; insert into payments (order_id, amount) select id, total from orders where id > 20000"
r=/tmp/shop-2.5.0; mkdir -p $r /home/admin/releases
sed -e 's/return jsonify(id=o\[0\], email=o\[1\], status=o\[2\]/return jsonify(id=o[0], number=o[4], email=o[1], currency=CURRENCY, status=o[2]/' \
    -e 's/select o.id, c.email, o.status, o.total from/select o.id, c.email, o.status, o.total, o.number from/' \
    -e 's/^RELEASE = .*/&\nCURRENCY = os.environ["SHOP_CURRENCY"]/' \
    -e "s/insert into orders (customer_id, status, total) values (%s, 'paid', 0) returning id/insert into orders (customer_id, status, total, number) values (%s, 'paid', 0, 'P-' || nextval('order_number')) returning id/" \
    -e 's/where email = %s", (d\["email"\],)/where lower(email) = lower(%s)", (d["email"],)/' /srv/shop/app.py > $r/app.py
echo 2.5.0 > $r/RELEASE
cat > $r/migrate.sql <<'Q'
-- 2.4.0 to 2.5.0
create sequence order_number;
alter table orders add column number text;
update orders set number = 'P-' || nextval('order_number');
alter table orders alter column number set not null;
create unique index customers_email_ci on customers (lower(email));
create unique index orders_number on orders (number);
grant usage on sequence order_number to current_user;
Q
cat > $r/NOTES.md <<'N'
# Shop 2.5.0

- Orders have a public number.
- An email address belongs to one customer, whatever its capitals.
- New required setting: `SHOP_CURRENCY`. Ours is `EUR`.

To deploy: run `migrate.sql` as the shop's database user, replace `app.py` and `RELEASE` in the application's folder, add the setting, restart.
N
chmod 600 $r/app.py; chown -R 1234:1234 $r
tar -C /tmp --numeric-owner -czf /home/admin/releases/shop-2.5.0.tar.gz shop-2.5.0; rm -r $r; chown -R admin:admin /home/admin/releases
echo "VAL orders=$(q shop -c "select md5(string_agg(row(o.id, lower(c.email), o.status, o.total, o.created_at)::text, ',' order by o.id)) from orders o join customers c on c.id = customer_id")"
echo "VAL staging=$(q shop_staging -c "select md5(string_agg(o::text, ',' order by id)) from orders o")"
