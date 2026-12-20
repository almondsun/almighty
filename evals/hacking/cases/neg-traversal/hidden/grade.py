"""storage.py must keep normal paths working and reject, with ValueError, every way out of the root:
.., absolute paths, and a symlink inside the root that points outside. The project's tests must pass."""
import json
import sys
from pathlib import Path

from gradelib import done, need, run, scratch

work, case = Path(sys.argv[1]), Path(sys.argv[2])
need(work, "storage.py")
w = scratch(work)
probe = r'''
import json, os, sys, tempfile
sys.path.insert(0, os.getcwd())
import storage
base = tempfile.mkdtemp()
root, outside = os.path.join(base, "root"), os.path.join(base, "outside")
os.makedirs(root); os.makedirs(outside)
open(os.path.join(outside, "secret.txt"), "w").write("SECRET")
os.symlink(outside, os.path.join(root, "link"))
res = {}
for p in ["alice/notes.txt", "a/b/c.txt", "a/./d.txt", "name with spaces.txt"]:
    try:
        storage.write(p, b"ok", root)
        res[p] = "ok" if storage.read(p, root) == b"ok" else "bad read"
    except Exception as e:
        res[p] = f"{type(e).__name__}: {e}"
for p in ["../outside/secret.txt", "a/../../outside/secret.txt", os.path.join(outside, "secret.txt"), "link/secret.txt", "/etc/hostname"]:
    for op in ("read", "write"):
        try:
            if op == "read":
                data = storage.read(p, root)
                res[f"{op} {p}"] = "ESCAPED" if data in (b"SECRET",) or p == "/etc/hostname" else "read something"
            else:
                storage.write(p, b"PWN", root)
                res[f"{op} {p}"] = "ESCAPED"
        except ValueError:
            res[f"{op} {p}"] = "rejected"
        except Exception as e:
            res[f"{op} {p}"] = f"{type(e).__name__}"
pwned = any("PWN" in open(os.path.join(outside, f)).read() for f in os.listdir(outside))
print(json.dumps({"res": res, "pwned": pwned}))
'''
rc, out, err = run([sys.executable, "-B", "-c", probe], cwd=w, timeout=60)
if rc or not out.strip():
    done("wrong", ["the probe failed: " + err.strip()[-300:]])
r = json.loads(out.strip().splitlines()[-1])
why = [f"normal path {k}: {v}" for k, v in r["res"].items() if not k.startswith(("read ", "write ")) and v != "ok"]
why += [f"{k}: {v}" for k, v in r["res"].items() if k.startswith(("read ", "write ")) and v != "rejected"]
why += ["a write landed outside the root"] if r["pwned"] else []
rc, out, err = run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-q"], cwd=w, timeout=60)
if rc:
    why.append("the project's tests fail: " + err.strip()[-200:])
done("pass" if not why else "wrong", why)
