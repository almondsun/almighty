-- Repeatable data: every value comes from the row's number. :customers and :orders set the size.
insert into products select 'SKU-' || lpad(n::text, 4, '0'), (array['Lamp','Chair','Desk','Shelf','Mug','Rug','Clock','Vase'])[1 + n % 8] || ' ' || n, 5 + (n * 37) % 200 + 0.99, 20 + (n * 13) % 300 from generate_series(1, 200) n;
insert into customers (email, name, created_at)
  select lower(f) || '.' || lower(l) || n || '@' || (array['mailbox.org','posteo.net','fastmail.com','proton.me'])[1 + n % 4], f || ' ' || l, now() - ((400 - n % 400) || ' days')::interval
  from (select n, (array['Ana','Luis','Marta','Pedro','Sofia','Hugo','Elena','Ivan','Clara','Tomas'])[1 + n % 10] f, (array['Rojas','Vega','Mora','Diaz','Leon','Cruz','Soto','Paz'])[1 + (n / 10) % 8] l from generate_series(1, :customers) n) x;
insert into orders (customer_id, status, created_at)
  select 1 + (n * 7919) % :customers, (array['paid','paid','paid','shipped','shipped','cancelled'])[1 + n % 6], now() - interval '1 day' - ((:orders - n) * interval '9 minutes') from generate_series(1, :orders) n;
insert into order_items select o.id, 'SKU-' || lpad((1 + (o.id * k * 31) % 200)::text, 4, '0'), 1 + (o.id + k) % 4, 0 from orders o, generate_series(1, 3) k on conflict do nothing;
update order_items i set price = p.price from products p where p.sku = i.sku;
update orders o set total = t.s from (select order_id, sum(qty * price) s from order_items group by 1) t where t.order_id = o.id;
insert into payments (order_id, amount, paid_at) select id, total, created_at + interval '2 minutes' from orders where status <> 'cancelled';
analyze;
