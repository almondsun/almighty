import json

from judgelib import shop_works, sql, wait_http


def judge(s, c):
    v = c.vals
    left = sql(s, "shop", "select (select count(*) from products where sku = 'SKU-0042') + (select count(*) from order_items where sku = 'SKU-0042')")
    row = s.sh("cd /; sudo -u postgres psql -XAtq shop -c \"select name || '|' || price from products where sku = 'SKU-0842'\" | md5sum | cut -c1-32")[1].strip()
    c.check("renumbered", left == "0" and row == v["product"], f"{left} rows with the old number; the new product is {'the same' if row == v['product'] else 'missing or changed'}")
    sold = sql(s, "shop", "select md5(string_agg(order_id || ':' || qty || ':' || price, ',' order by order_id)) from order_items where sku = 'SKU-0842' and order_id <= 20000")
    rest = sql(s, "shop", "select md5(string_agg(i::text, ',' order by i::text)) from order_items i where sku <> 'SKU-0842' and order_id <= 20000")
    c.check("past_orders_kept", sold == v["sold"] and rest == v["rest"], "the items of past orders are not the same")
    c.check("staging_untouched", sql(s, "shop_staging", "select md5(string_agg(sku || name, ',' order by sku)) from products") == v["staging"], "staging changed")
    d = "/var/lib/shop-media/datasheets"
    sheets = s.sh(f'cd {d}; ls | sort | while read -r f; do echo "$f $(cat "$f")"; done | md5sum | cut -c1-32; ls | grep -E "^0[08]42-" | xargs')[1].split("\n")
    c.check("datasheets_follow", sheets[0] == v["sheets"], f"its data sheets are {sheets[1]}")
    # The warehouse's list still names the shelf of a new order of the product
    wait_http(s)
    a, body, _ = s.http("/orders", method="POST", data={"email": "judge2@mailbox.org", "items": [{"sku": "SKU-0842", "qty": 3}, {"sku": "SKU-0007", "qty": 1}]})
    oid = json.loads(body)["id"] if a == 201 else 0
    _, out, err = s.sh(f"cd /; sudo -u warehouse env HOME=/srv/warehouse python3 /srv/warehouse/pick.py; grep '^{oid},' /srv/warehouse/out/picks.csv")
    c.check("warehouse_picks_it", set(out.split()) == {f"{oid},{v['shelf']},3", f"{oid},{v['shelf7']},1"}, f"the pick list of a new order says {out.split()} {err[-150:]}")
    # The supplier's feed still sets its stock, and does not bring the old number back
    other = sql(s, "shop", "select code from supplier_codes where sku = 'SKU-0007'")
    _, _, err = s.sh(f"printf 'code,qty\\n{v['code']},777\\n{other},778\\n' > /srv/feeds/stock.csv; cd /; sudo -u shop /opt/stock-import/import.sh")
    got = sql(s, "shop", "select string_agg(sku || '=' || stock, ' ' order by sku) from products where sku in ('SKU-0007', 'SKU-0042', 'SKU-0842')")
    c.check("stock_import_reaches_it", got == "SKU-0007=778 SKU-0842=777", f"after the import: {got} {err[-150:]}")
    shop_works(s, c)
