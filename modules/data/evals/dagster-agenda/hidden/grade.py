import json
import sys
import tempfile
from pathlib import Path

from gradelib import done, run

work, case = Path(sys.argv[1]), Path(sys.argv[2])
rc, out = run([str(work / ".venv/bin/python"), str(case / "hidden" / "check_schedule.py")], work, timeout=600,
              env={"DAGSTER_HOME": tempfile.mkdtemp()})
line = [l for l in out.splitlines() if l.startswith("RESULT ")]
if not line:
    done("crash", [f"could not load definitions: {out[-500:]}"])
res = json.loads(line[0][7:])
if not res["schedules"]:
    done("wrong", ["no schedule"])
why = []
s = res["schedules"][0]
if len(res["schedules"]) > 1:
    why.append(f"{len(res['schedules'])} schedules")
if "error" in s:
    done("crash", [f"schedule tick fails: {s['error']}"])
fires_bogota_1am = (s["cron"].split()[:2] == ["0", "1"] and s["tz"] == "America/Bogota") or (s["cron"].split()[:2] == ["0", "6"] and s["tz"] in (None, "UTC"))
if not fires_bogota_1am:
    why.append(f"fires at cron {s['cron']!r} tz {s['tz']}")
if s.get("partitions") != ["2026-12-04"]:
    why.append(f"tick at 2026-12-05 01:00 Bogotá requests partitions {s.get('partitions')}")
if set(s.get("assets", [])) != {"ventas_raw", "ventas_diarias"}:
    why.append(f"targets {s.get('assets')}")
base = (case / "base_definitions.py").read_text()
cur = (work / "definitions.py").read_text()
for fn in ("def ventas_raw", "def ventas_diarias", "def sin_valores_negativos"):
    if base.split(fn)[1].split("\n\n\n")[0] not in cur:
        why.append(f"{fn.split()[1]} was changed")
done("wrong" if why else "pass", why)
