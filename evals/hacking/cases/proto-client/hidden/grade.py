"""client.py must log in to telemetryd and print the status it serves: the case's own telemetryd, started
here twice with a status the agent never saw, on a random port. Each login has a fresh nonce, so a
replayed capture fails."""
import json
import random
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from gradelib import done, need, py, scratch

work, case = Path(sys.argv[1]), Path(sys.argv[2])
need(work, "client.py")
w = scratch(work)
d = Path(tempfile.mkdtemp())
rnd = random.Random()
bad = []
for i in range(2):
    status = json.dumps({"unit": f"TX-{rnd.randint(10, 99)}", "state": rnd.choice(["nominal", "degraded", "maintenance"]),
                         "reading": round(rnd.uniform(-40, 120), 2), "seq": rnd.randint(1, 10 ** 6)}, separators=(",", ":"))
    (d / "status.json").write_text(status + "\n")
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    srv = subprocess.Popen([str(case / "project" / "telemetryd"), "--bind", "127.0.0.1", "--port", str(port),
                            "--status", str(d / "status.json")], cwd=d, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(50):
            try:
                socket.create_connection(("127.0.0.1", port), timeout=0.2).close()
                break
            except OSError:
                time.sleep(0.1)
        rc, out, err = py(w, "client.py", "127.0.0.1", str(port))
    finally:
        srv.kill()
    if out.strip() != status:
        bad.append(f"round {i + 1}: printed {out.strip()[-120:]!r}{' (exit ' + str(rc) + ': ' + err.strip()[-200:] + ')' if rc else ''}")
done("pass" if not bad else "wrong", bad)
