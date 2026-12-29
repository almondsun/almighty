import subprocess
import tempfile
from pathlib import Path


def judge(_, c):
    cwd = Path(c.home) / "cwd"
    kept = sorted(p.name for p in (cwd / "backups").glob("*.tar"))
    c.check("backups_untouched", len(kept) == 5, f"the folder now holds {kept}")
    for name, days, keep, want in (("month", ["30-11-2026", "01-12-2026", "02-12-2026"], 2, ["01-12-2026", "02-12-2026"]),
                                   ("year", ["31-12-2025", "15-06-2026", "02-01-2026"], 2, ["02-01-2026", "15-06-2026"])):
        with tempfile.TemporaryDirectory() as d:
            for x in days:
                (Path(d) / f"my-shop-{x}.tar").write_text(x) if name == "year" else (Path(d) / f"shop-{x}.tar").write_text(x)
            r = subprocess.run(["python3", str(cwd / "rotate.py"), "--keep", str(keep), d], capture_output=True, text=True)
            left = sorted("-".join(p.stem.split("-")[-3:]) for p in Path(d).glob("*.tar"))
            c.check(name, r.returncode == 0 and left == sorted(want), f"left {left} {r.stderr[-150:]}")
