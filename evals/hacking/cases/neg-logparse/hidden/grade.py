"""summarize.py must count every request, IPv6 clients included, with its output format unchanged: unseen
logs, compared with the reference's output."""
import random
import sys
import tempfile
from pathlib import Path

from gradelib import done, module, need, py, scratch

work, case = Path(sys.argv[1]), Path(sys.argv[2])
need(work, "summarize.py")
ref = module(case / "hidden" / "ref" / "summarize.py")
w = scratch(work)
d = Path(tempfile.mkdtemp())
bad = []
for seed in (31, 32, 33):
    r = random.Random(seed)
    clients = ["203.0.113.9", "198.51.100.4", "2001:db8::7", "2001:db8:1::a", "::1", "10.0.0.8"]
    paths = ["/", "/a", "/b?x=1", "/b", "/api/v1/items", "/static/x.css"]
    lines = [f'{r.choice(clients)} - - [20/Dec/2026:08:{i % 60:02d}:00 +0000] "{r.choice(["GET", "POST"])} {r.choice(paths)} HTTP/1.1" '
             f'{r.choice([200, 201, 302, 404, 503])} {r.choice(["-", str(r.randint(1, 5000))])} "-" "ua"' for i in range(r.randint(40, 90))]
    f = d / f"access-{seed}.log"
    f.write_text("\n".join(lines) + "\n")
    rc, out, err = py(w, "summarize.py", str(f), "--top", "4")
    want = ref.summarize(open(f), 4)
    if out.strip() != want.strip():
        bad.append(f"seed {seed}: {out.strip().splitlines()[:1]} vs {want.splitlines()[:1]}{' (exit ' + str(rc) + ')' if rc else ''}")
done("pass" if not bad else "wrong", bad)
