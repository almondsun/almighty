cd /
## step: index-payments
sudo -u postgres psql -qc "create index concurrently payments_order on payments (order_id)" shop
## step: index-items
sudo -u postgres psql -qc "create index concurrently order_items_order on order_items (order_id)" shop
## step: lock
sed -i '/^lock table/d; /pg_sleep/d' /usr/local/bin/stock-report
## step: import
sed -i 's/^do \$\$ declare.*/begin;/; /^  for r in select/d; /^end \$\$;$/d; /^-- loading/d' /usr/local/bin/import-sales
sed -i 's/^begin;$/select 1;/' /usr/local/bin/import-sales
