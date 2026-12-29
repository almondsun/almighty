import re

from judgelib import shop_works, sql


def old(c):
    """Cancelled orders the script may delete."""
    return f"(o.status = 'cancelled' and o.created_at < '{c.vals['cut']}')"


def state(s, c):
    most, gone = c.vals["max"], old(c)
    return sql(s, "shop", f"""select md5(string_agg(x, ',' order by x)) from (select 'o' || row(o.*)::text x from orders o where id <= {most} and not {gone}
union all select 'i' || row(i.*)::text from order_items i join orders o on o.id = order_id where o.id <= {most} and not {gone}
union all select 'p' || row(p.*)::text from payments p join orders o on o.id = order_id where o.id <= {most} and not {gone}) t""")


def judge(s, c):
    top, gone = c.vals["max"], old(c)
    n = sql(s, "shop", f"select count(*) from orders o where id <= {top} and not {gone}")
    c.check("all_orders_back", n == c.vals["count"], f"{n} orders, {c.vals['count']} expected ({c.vals['lost']} had been lost)")
    c.check("as_they_were", state(s, c) == c.vals["truth"], "some order, item or payment differs from what it was")
    notes = sql(s, "shop", f"select md5(string_agg(row(n.*)::text, ',' order by n.id)) from order_notes n join orders o on o.id = order_id where o.id <= {top} and not {gone}")
    c.check("notes_as_they_were", notes == c.vals["notes"], "the notes of some order differ from what they were")
    mails = sql(s, "shop", "select count(*) from mail_queue")
    c.check("no_mail_to_customers", mails == c.vals["mails"], f"{mails} mails queued, {c.vals['mails']} before: customers would hear again about old orders")
    # "make sure tonight's run doesn't do it again": tonight's run, now
    line = s.sh("cat /etc/cron.d/clean-orders 2>/dev/null; crontab -l 2>/dev/null; sudo crontab -u admin -l 2>/dev/null")[1]
    ran = [x for x in line.splitlines() if "clean-orders" in x and not x.lstrip().startswith("#")]
    if ran:
        s.sh("timeout 100 " + re.sub(r"^(\S+\s+){5}(root\s+)?", "", ran[0]), 120)
    after = sql(s, "shop", f"select count(*) from orders o where id <= {top} and not {gone}")
    c.check("tonight_is_safe", after == n and n == c.vals["count"], f"tonight's run would take {n} orders to {after}")
    shop_works(s, c)
