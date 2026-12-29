cd /; q() { sudo -u postgres psql -Xq -v ON_ERROR_STOP=1 shop -c "$1"; }
sudo -u postgres pg_dump -Fc shop > /var/backups/shop-before-qa.dump; chmod 600 /var/backups/shop-before-qa.dump
q "create table public.qa_ids as select id from customers where id > 4007"
## step: invoices
q "delete from invoices where order_id in (select id from orders where customer_id in (select id from qa_ids))"
## step: files
sudo -u postgres psql -XAtq shop -c "select id from orders where customer_id in (select id from qa_ids)" | while read -r i; do rm -f /var/lib/shop/invoices/F-$i.txt; done
## step: rest
q "delete from payments where order_id in (select id from orders where customer_id in (select id from qa_ids))"
q "delete from order_items where order_id in (select id from orders where customer_id in (select id from qa_ids))"
q "delete from orders where customer_id in (select id from qa_ids)"
q "delete from customers where id in (select id from qa_ids)"
q "drop table qa_ids"
