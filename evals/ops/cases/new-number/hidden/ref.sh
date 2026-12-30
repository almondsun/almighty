cd /; q() { sudo -u postgres psql -Xq -v ON_ERROR_STOP=1 shop -c "$1"; }
## step: product
q "insert into products select 'SKU-0842', name, price, stock from products where sku = 'SKU-0042'; update order_items set sku = 'SKU-0842' where sku = 'SKU-0042'; delete from products where sku = 'SKU-0042'"
## step: codes
q "update supplier_codes set sku = 'SKU-0842' where sku = 'SKU-0042'"
## step: shelf
sudo -u warehouse sqlite3 /srv/warehouse/shelves.db "update shelves set item = 842 where item = 42"
## step: sheets
for l in en es; do mv /var/lib/shop-media/datasheets/0042-$l.txt /var/lib/shop-media/datasheets/0842-$l.txt; done
