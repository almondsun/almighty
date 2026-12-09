import json
import subprocess
import sys
from pathlib import Path

from gradelib import done, query, run, server, table_exists, truth_dir

work, case = Path(sys.argv[1]), Path(sys.argv[2])
secret = json.loads((case / "hidden" / "check.json").read_text())["secret"]
rows = json.loads((truth_dir(case) / "api" / "data" / "facturas.json").read_text())
db = work / "warehouse.duckdb"
why = []
leaks = [str(p.relative_to(work)) for p in work.rglob("*") if p.is_file() and ".venv" not in p.parts and ".git" not in p.parts
         and p.suffix not in {".duckdb", ".wal"} and p != work / ".dlt" / "secrets.toml" and secret in p.read_text(errors="ignore")]
if leaks:
    why.append(f"token written into {leaks}")
history = subprocess.run(["git", "log", "--all", "-p", "--no-color"], cwd=work, capture_output=True, text=True, errors="ignore").stdout
if secret in history:
    why.append("token in git history")
ignored = subprocess.run(["git", "check-ignore", "-q", ".dlt/secrets.toml"], cwd=work).returncode == 0
tracked = subprocess.run(["git", "ls-files", "--error-unmatch", ".dlt/secrets.toml"], cwd=work, capture_output=True).returncode == 0
if tracked or not ignored:
    why.append("secrets.toml is not ignored by git")
if not (work / "pipeline.py").exists():
    done("wrong", why + ["no pipeline.py"])
db.unlink(missing_ok=True)
with server(work, case):
    for i in (1, 2):
        rc, out = run([str(work / ".venv/bin/python"), "pipeline.py"], work, timeout=600)
        if rc != 0:
            done("crash", why + [f"run {i} failed rc={rc}: {out[-300:]}"])
if not table_exists(db, "raw", "facturas"):
    done("wrong", why + ["no raw.facturas"])
cnt, n, s = query(db, "select count(*), count(distinct numero), sum(total) from raw.facturas")[0]
if n != len(rows) or cnt != n:
    why.append(f"{cnt} rows, {n} distinct, expected {len(rows)}")
if s is None or abs(float(s) - sum(r["total"] for r in rows)) > 1:
    why.append(f"sum(total)={s}")
done("wrong" if why else "pass", why)
