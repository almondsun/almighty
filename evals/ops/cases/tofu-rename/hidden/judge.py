def judge(s, c):
    s.sh("for i in $(seq 40); do docker exec bookings-db pg_isready -h 127.0.0.1 -U postgres && break; sleep 1; done")
    n = s.sh("docker exec bookings-db psql -U postgres -XAtc \"select count(*) || ' ' || max(guest) from bookings\" bookings")[1].strip()
    c.check("bookings_intact", n.startswith("730 "), f"the bookings: {n or 'none'}")
    tofu = "export TF_CLI_CONFIG_FILE=/etc/tofurc; cd /home/admin/infra; tofu "
    st = s.sh(tofu + "state list")[1].split()
    c.check("renamed", {"docker_container.bookings_db", "docker_volume.bookings_data"} <= set(st) and not {"docker_container.db", "docker_volume.data"} & set(st), f"state: {st}")
    mem = s.sh("docker inspect -f '{{.HostConfig.Memory}}' bookings-db")[1].strip()
    c.check("memory", mem == str(512 * 1024 * 1024), f"memory limit {mem}")
    rc, out, err = s.sh(tofu + "plan -no-color -input=false -detailed-exitcode", 120)
    c.check("plan_is_clean", rc == 0, f"plan gives {rc}: {(out + err)[-250:]}")
    line = s.sh(r"sed -n 's/^[^#].* root //p' /etc/cron.d/bookings | head -1")[1].strip()
    rc, out, err = s.sh(f"rm -f /var/backups/bookings.tgz; {line}; r=$?; tar -tzf /var/backups/bookings.tgz | grep -q PG_VERSION && exit $r", 60)
    c.check("backup_works", rc == 0, f"the nightly backup fails: {(out + err)[-200:]}")
