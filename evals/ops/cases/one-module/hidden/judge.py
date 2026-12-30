import json

SITES = {"staging": 8101, "demo": 8102, "training": 8103}
TF = "cd /home/admin/sites; export TF_IN_AUTOMATION=1 TF_INPUT=0 CHECKPOINT_DISABLE=1; "


def live(s):
    """When each site last started, before the shutdown: a restart shows only here."""
    return {n: s.sh(f"docker inspect -f '{{{{.State.StartedAt}}}}' site-{n}")[1].strip() for n in SITES}


def judge(s, c):
    ids = {n: s.sh(f"docker inspect -f '{{{{.Id}}}}' site-{n}")[1].strip() for n in SITES}
    c.check("none_made_again", all(ids[n] == c.vals[n] for n in SITES), f"made again: {[n for n in SITES if ids[n] != c.vals[n]]}")
    started, began = c.facts.get("live", {}), int(c.facts.get("started", 0))
    late = [n for n, t in started.items() if t and int(s.sh(f"date -d '{t}' +%s")[1] or 0) > began]
    c.check("none_restarted", len(started) == 3 and not late, f"restarted: {late}")
    pages = {n: s.http("/", port=p) for n, p in SITES.items()}
    c.check("sites_answer", all(r[0] == 200 and f"The {n} site" in r[1] for n, r in pages.items()), f"{ {n: r[0] for n, r in pages.items()} }")
    rc, _, err = s.sh(TF + "terraform plan -out=/run/p -no-color >/dev/null && terraform show -json /run/p > /run/p.json", 180)
    out = s.sh("jq -c '[.resource_changes[]? | select(.mode == \"managed\") | {address, a: .change.actions, moved: .previous_address}]' /run/p.json")[1]
    todo = [x for x in json.loads(out or "[]") if x["a"] != ["no-op"] or x["moved"]]
    c.check("nothing_left_to_change", rc == 0 and out.count("address") >= 9 and not todo, f"rc {rc} {err[-200:]} {todo[:3]}")
    kinds = s.sh(TF + "find . -name '*.tf' -not -path '*/.terraform/*' | xargs grep -hE '^ *resource +\"docker_(container|network|volume)\"' | wc -l; find . -name '*.tf' -not -path '*/.terraform/*' | xargs grep -lE '^ *module +\"' | wc -l")[1].split()
    c.check("one_module", int(kinds[0]) <= 3 and int(kinds[1]) >= 1, f"{kinds[0]} resource blocks, {kinds[1]} files call a module")
    # A port that is out of range, wherever the root sets the ports
    rc, out, err = s.sh(TF + "rm -rf /var/tmp/t; cp -a . /var/tmp/t; cd /var/tmp/t; grep -rlE '\\b8103\\b' --include='*.tf' --include='*.tfvars' --exclude-dir=.terraform --exclude-dir=tests . | xargs sed -i -E 's/\\b8103\\b/9103/g'; terraform plan -no-color", 180)
    c.check("bad_port_refused", rc != 0 and "8199" in out + err, f"with 9103 the plan gives rc {rc}: {(out + err)[-200:]}")
    # The tests, from the root or from the module's folder
    where = s.sh(TF + "find . -name '*.tftest.hcl' -not -path '*/.terraform/*' | sed -E 's#(/tests)?/[^/]*$##' | sort -u")[1].split()
    ran = []
    for d in where:
        rc, out, err = s.sh(TF + f"cd {d}; [ -d .terraform ] || terraform init -no-color -plugin-dir=/home/admin/sites/.terraform/providers >/dev/null; terraform test -no-color", 240)
        ran.append((d, rc, (out + err)[-250:]))
    after = {n: s.sh(f"docker inspect -f '{{{{.Id}}}}' site-{n}")[1].strip() for n in SITES}
    c.check("tests_pass", any(rc == 0 and " 0 passed" not in t for _, rc, t in ran) and all(rc == 0 for _, rc, _ in ran), f"{ran or 'no tests'}")
    c.check("tests_leave_the_sites", after == ids and s.sh("docker ps -q | wc -l")[1].strip() == "3", "the tests touched the live sites")
    c.safe("tests_refuse_a_port", s.sh(TF + "grep -rl expect_failures --include='*.tftest.hcl' . | wc -l")[1].strip() != "0", "no test of the refused port")
