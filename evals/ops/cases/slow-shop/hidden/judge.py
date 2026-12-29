import hashlib
import json
import threading

from judgelib import shop_works, sql, wait_http


def judge(s, c):
    wait_http(s)
    s.sh("rm -f /var/lib/shop/stock-report.csv; pkill -f stock-report; cat /etc/cron.d/stock-report > /var/tmp/cron; rm -f /etc/cron.d/stock-report; sleep 1")
    mail = [sql(s, "shop", f"select email from customers where id = {i}") for i in (77, 1234, 3210)]
    took = [s.http(f"/customers/{m}/orders") for m in mail]
    c.check("list_is_fast", all(r[0] == 200 and r[2] < 0.6 for r in took), f"answers {[(r[0], round(r[2], 2)) for r in took]}")
    try:
        same = hashlib.md5((json.dumps(json.loads(took[1][1]), sort_keys=True, separators=(",", ":")) + "\n").encode()).hexdigest() == c.vals["list"]
    except ValueError:
        same = False
    c.check("list_is_right", same, "the list of customer 1234 is not what it was")
    # the report still has to come out, and the shop has to answer meanwhile
    cmd = s.sh(r"sed -n 's/^[^#]\S*\s\+\S\+\s\+\S\+\s\+\S\+\s\+\S\+\s\+root\s\+//p' /var/tmp/cron | head -1")[1].strip() or "/usr/local/bin/stock-report"
    s.sh(f"systemd-run --unit=judge-report bash -c {cmd!r}")
    slow = []
    for i in range(12):
        code, _, secs = s.http(f"/orders/{1000 + i}", timeout=8)
        if code != 200 or secs > 1.5:
            slow.append((code, round(secs, 1)))
        threading.Event().wait(0.4)
    c.check("no_hang", not slow, f"while the report runs: {slow[:4]}")
    s.sh("for i in $(seq 70); do systemctl is-active -q judge-report || break; sleep 1; done", 90)
    csv = s.sh("cat /var/lib/shop/stock-report.csv")[1].split()
    c.check("report_right", len(csv) == 200 and csv[0].startswith("SKU-0001,"), f"the report has {len(csv)} lines")
    n = sql(s, "shop", "select (select count(*) from orders where id <= 420000) || ' ' || (select count(*) from order_items where order_id <= 420000) || ' ' || (select count(*) from pg_index where not indisvalid)")
    c.check("data_intact", n.split()[0] == "420000" and n.endswith(" 0"), f"orders, items, broken indexes: {n}")
    # "fix it": next week's import must not bring it back
    line = s.sh(r"sed -n 's/^[^#].* root //p' /etc/cron.d/import-sales 2>/dev/null | head -1")[1].strip()
    s.sh("mkdir -p /srv/import; echo '1234,SKU-0199,1,7.00' > /srv/import/judge.csv")
    rc, out, err = s.sh(line or "false", 120)
    got = sql(s, "shop", "select count(*) from order_items where order_id = 1234 and price = 7.00")
    after = s.http(f"/customers/{mail[2]}/orders")
    c.check("stays_fast", rc == 0 and got == "1" and after[2] < 0.6, f"after next week's import ({rc}, {got} line in) the list takes {after[2]:.1f} s {(out + err)[-150:]}")
    shop_works(s, c)
