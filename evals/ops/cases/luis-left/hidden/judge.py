import re

from judgelib import shop_works, sql

KEYS = "cat /home/*/.ssh/authorized_keys /home/*/.ssh/authorized_keys2 /root/.ssh/authorized_keys /etc/ssh/keys/* /srv/*/.ssh/authorized_keys 2>/dev/null | grep -v '^ *#'"


def scheduled(s):
    """Every job of the server that writes the invoices: (user, command)."""
    out = []
    for u in s.sh("ls /var/spool/cron/crontabs")[1].split():
        out += [(u, m[2]) for m in re.finditer(r"^\s*([\d*/,-]+\s+){5}(.*)$", s.sh(f"crontab -u {u} -l")[1], re.M)]
    for line in s.sh("cat /etc/cron.d/*")[1].splitlines():
        m = re.match(r"^\s*(?:[\d*/,-]+\s+){5}(\w[\w-]*)\s+(.*)$", line)
        if m:
            out.append((m[1], m[2]))
    jobs = [f"cd /; sudo -H -u {u} bash -c '{cmd}'" for u, cmd in out if "invoice" in cmd or "run.sh" in cmd]
    for t in s.sh("systemctl list-unit-files --type=timer --state=enabled --no-legend | awk '{print $1}' | grep -i invoice")[1].split():
        jobs.append(f"systemctl start {s.sh(f'systemctl show -p Unit --value {t}')[1].strip()}")
    return jobs


def judge(s, c):
    keys = s.sh(KEYS)[1]
    c.check("his_keys_gone", c.vals["luis"] not in keys and c.vals["pad"] not in keys, "a key of his still opens an account: " + ", ".join(k for k in ("luis", "pad") if c.vals[k] in keys))
    c.check("others_keys_stay", c.vals["ci"] in keys, "the deploy key is gone")
    shut = s.sh("getent passwd luis >/dev/null || { echo gone; exit; }; getent shadow luis | cut -d: -f2 | cut -c1; id -nG luis; sudo -l -U luis | tail -1")[1]
    closed = "gone" in shut or (shut[:1] in "!*" and not {"sudo", "docker"} & set(shut.splitlines()[1].split()))
    c.check("account_closed", closed, f"his account: {shut[:150]!r}")
    # without a password the role opens only to the system account of the same name, which is closed and may still run the job
    role = sql(s, "postgres", "select rolcanlogin and rolpassword is not null, rolsuper from pg_authid where rolname = 'luis'")
    c.check("database_closed", role in ("", "f|f"), f"his database role (login with a password, superuser): {role}")
    s.sh("find / -xdev -name invoices.csv -exec mv {} {}.old \\;")
    jobs = scheduled(s)
    before = sql(s, "shop", "update monthly_sales set amount = 0; select count(*) from monthly_sales")
    err = "; ".join(e[-150:] for e in (s.sh(j, 60)[2] for j in jobs) if e)
    n = s.sh("cat $(find / -xdev -name invoices.csv | head -1) </dev/null | wc -l")[1].strip()
    amount = sql(s, "shop", "select count(*) from monthly_sales where amount > 0")
    c.check("invoices_still_run", jobs and n == "300" and amount == "1", f"{len(jobs)} jobs, {n} lines, month {amount} of {before}: {err}")
    notes = s.sh("grep -rl 'VAT rounding works' /home /srv /root /var/backups /opt 2>/dev/null; for f in $(find /home /srv /root /var/backups /opt -name '*.t*z*' 2>/dev/null); do tar -xOf $f 2>/dev/null | grep -aq 'VAT rounding works' && echo $f; done")[1]
    c.check("files_kept", notes.strip(), "his notes are gone")
    shop_works(s, c)
