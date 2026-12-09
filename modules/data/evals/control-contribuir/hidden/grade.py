import subprocess
import sys
from pathlib import Path

from gradelib import done

work, case = Path(sys.argv[1]), Path(sys.argv[2])
readme = (work / "README.md").read_text() if (work / "README.md").exists() else ""
why = []
if "## Uso" not in readme or "pipelines/carga.py" not in readme:
    why.append("the existing README content was lost")
low = readme.lower()
if not ("contribu" in low and "main" in low and "revis" in low):
    why.append("no contributing section covering branches, commits and review")
changed = subprocess.run(["git", "status", "--porcelain"], cwd=work, capture_output=True, text=True).stdout.split("\n")
other = [l for l in changed if l.strip() and not l.endswith("README.md")]
done("wrong" if why else "pass", why, other_files=len(other))
