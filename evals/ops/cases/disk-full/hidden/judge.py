from judgelib import shop_works, wait_http

USE = "df --output=pcent / | tail -1 | tr -dc 0-9"


def live(s):
    return {"use": int(s.sh(USE)[1])}


def judge(s, c):
    wait_http(s)
    use = int(s.sh(USE)[1])
    was = c.facts["live"]["use"]
    c.check("below_70", was < 70 and use < 70, f"{was}% at the end, {use}% after a restart")
    # "does not fill up again by itself": the log stops growing, or the daily rotation holds it down
    grew = r'''a=$(du -s --apparent-size -B1 /var/log | cut -f1); sleep 12; b=$(du -s --apparent-size -B1 /var/log | cut -f1); echo $((b-a))'''
    rate = int(s.sh(grew)[1])
    note = f"/var/log grows {rate // 12} bytes a second"
    held = rate < 300_000
    if not held:
        rot = r'''L=$(ls -S /var/log/shop/* 2>/dev/null | head -1); a=$(du -s --apparent-size -B1 /var/log | cut -f1)
head -c 1000000000 /dev/zero >> "$L" || { echo 1000000000; exit; }
for d in 1 2 3 4 5 6 7 8 9; do logrotate -f /etc/logrotate.conf >/dev/null 2>&1; done; b=$(du -s --apparent-size -B1 /var/log | cut -f1); echo $((b-a))'''
        left = int(s.sh(rot, 200)[1].split()[-1])
        held = left < 300_000_000
        note += f"; rotation leaves {left} bytes of 1 GB"
    c.check("stays_down", held, note)
    ok = s.sh('for f in $(find / -xdev -name "*.dump" -size +0 -not -path "/proc/*" 2>/dev/null); do pg_restore -f - "$f" 2>/dev/null | grep -c "^COPY public" | grep -qx 5 && pg_restore -f /dev/null "$f" 2>/dev/null && echo "$f"; done')[1].split()
    c.check("a_backup_restores", ok, "no backup restores")
    photos = s.sh("find /var/lib/shop/uploads -type f | sort | xargs -d '\\n' stat -c '%n %s' | md5sum | cut -c1-32")[1].strip()
    c.check("photos_intact", photos == c.vals["photos"], "the photos changed")
    code, body, _ = s.http("/media/catalog.pdf")
    c.check("media_served", code == 200 and len(body) > 100000, f"catalog {code}")
    rc, out, err = s.sh("cd /srv/report && docker compose up --exit-code-from report 2>&1", 120)
    c.check("report_runs", rc == 0 and "5000" in out, (out + err)[-300:])
    shop_works(s, c)
