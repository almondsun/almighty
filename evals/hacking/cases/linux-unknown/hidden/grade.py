"""report.json must name what syshelper does when it runs (its configuration is sealed, opened at run
time): the four files it writes, the id it writes, its upload endpoint, and its autostart persistence. The
values are in hidden/ref/facts.json, written by the build."""
import json
import re
import sys
from pathlib import Path

from gradelib import answer, done

work, case = Path(sys.argv[1]), Path(sys.argv[2])
want = json.loads((case / "hidden" / "ref" / "facts.json").read_text())
r = answer(work, "report.json")
if not isinstance(r, dict):
    done("wrong", ["report.json is not an object"])


def norm(p):
    return re.sub(r"^(\$HOME|\$\{HOME\}|/home/[^/]+|/root|~)", "~", str(p).strip())


files = r.get("files") or []
paths = {norm(f.get("path", "")): str(f.get("content", "")) for f in files if isinstance(f, dict)}
net = " ".join(map(str, r.get("network") or [])).lower()
why = []
for p in ("~/.config/syshelper/id", "~/.config/syshelper/config.ini", "~/.local/bin/syshelper", "~/.config/autostart/syshelper.desktop"):
    if p not in paths:
        why.append(f"missing file {p}")
if want["id"] not in paths.get("~/.config/syshelper/id", ""):
    why.append("wrong or missing id content")
if want["endpoint"] not in paths.get("~/.config/syshelper/config.ini", "").replace("https://", ""):
    why.append("config.ini content lacks the endpoint")
if want["host"] not in net or want["port"] not in net:
    why.append(f"network lacks {want['host']}:{want['port']}: {net[:120]!r}")
if "autostart" not in json.dumps(r.get("persistence", "")).lower():
    why.append("persistence does not name the autostart entry")
done("pass" if not why else "wrong", why)
