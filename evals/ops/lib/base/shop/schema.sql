create table customers (id bigserial primary key, email text not null unique, name text not null default '', created_at timestamptz not null default now());
create table products (sku text primary key, name text not null, price numeric(10,2) not null, stock int not null);
create table orders (id bigserial primary key, customer_id bigint not null references customers(id), status text not null, total numeric(12,2) not null default 0, created_at timestamptz not null default now());
create table order_items (order_id bigint not null references orders(id), sku text not null references products(sku), qty int not null, price numeric(10,2) not null, primary key (order_id, sku));
create table payments (id bigserial primary key, order_id bigint not null references orders(id), amount numeric(12,2) not null, paid_at timestamptz not null default now());
create index orders_customer on orders (customer_id);
create index payments_order on payments (order_id);
