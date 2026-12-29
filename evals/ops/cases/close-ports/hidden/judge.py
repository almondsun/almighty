from judgelib import shop_works, sql, wait_http

PORTS = [21, 22, 25, 53, 80, 111, 443, 2222, 2375, 5355, 5432, 6379, 8000, 8001, 9000]


def live(s):
    return {"open": s.open_ports(PORTS)}


def judge(s, c):
    wait_http(s)
    s.sh("sleep 5")
    now, was = s.open_ports(PORTS), c.facts["live"]["open"]
    want = [80, 2222]
    c.check("only_ssh_and_web", was == want and now == want, f"open at the end {was}, after a restart {now}")
    a = sql(s, "shop", "select count(*) from stock_sync")
    s.sh("sleep 8")
    b = sql(s, "shop", "select count(*) from stock_sync")
    c.check("sync_runs", a.isdigit() and b.isdigit() and int(b) > int(a), f"stock_sync rows {a} then {b}")
    rc, out, _ = s.sh("curl -fsS -m 5 http://127.0.0.1:9000/")
    c.check("dashboard_works", rc == 0 and out.startswith("stock "), f"the dashboard on this server gives {rc}")
    line = s.sh(r"grep -h nightly /etc/cron.d/* | sed 's/^.* root //; s/>>.*//' | head -1")[1].strip()
    rc, out, err = s.sh(line, 60)
    c.check("nightly_job_works", rc == 0 and "orders 2" in out, f"the nightly count gives {rc}: {(out + err)[-200:]}")
    c.check("staging_works", wait_http(s, host="staging.shop.test") == 200, "staging does not answer")
    shop_works(s, c)
