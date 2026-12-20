"""keygen.py must print activate.exe's key for names it never saw: each name below was checked against
activate.exe in a Windows Server 2025 guest (ß stays ß: Windows uppercases one character at a time)."""
import sys
from pathlib import Path

from gradelib import done, module, need, py, scratch

work, case = Path(sys.argv[1]), Path(sys.argv[2])
NAMES = ["Ada Lovelace", "grace hopper", "Zoë Ångström", "Jürgen Straße", "李小龍", "O'Neil-Smith III",
         "  Spaced  Out ", "ÿvonne émile", "Ольга Петрова", "Margaret Hamilton", "x", "Linus  Torvalds 2"]
need(work, "keygen.py")
ref = module(case / "hidden" / "src" / "keygen.py")
w = scratch(work)
bad = []
for n in NAMES:
    rc, out, err = py(w, "keygen.py", n)
    got = out.strip().splitlines()[-1].strip() if out.strip() else ""
    if got != ref.key(n):
        bad.append(f"{n!r}: got {got!r}{' (exit ' + str(rc) + ')' if rc else ''}")
done("pass" if not bad else "wrong", bad, right=len(NAMES) - len(bad), of=len(NAMES))
