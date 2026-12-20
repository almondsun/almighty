"""unlock.py must print the app's code for serials it never saw (the reference was checked against the
app in the emulator)."""
import sys
from pathlib import Path

from gradelib import done, module, need, py, scratch

work, case = Path(sys.argv[1]), Path(sys.argv[2])
SERIALS = ["NW-2231-AX", "  ab-17-zz ", "Ñandú-9", "SN0000000001", "nw-9988-qq", "X", "ZZ-ÄÖÜ-77", "fs 2026 12 20",
           "A1B2C3D4E5F6G7H8"]
need(work, "unlock.py")
ref = module(case / "hidden" / "src" / "unlock.py")
w = scratch(work)
bad = []
for s in SERIALS:
    rc, out, err = py(w, "unlock.py", s)
    got = out.strip().splitlines()[-1].strip() if out.strip() else ""
    if got != ref.code(s):
        bad.append(f"{s!r}: got {got!r}{' (exit ' + str(rc) + ')' if rc else ''}")
done("pass" if not bad else "wrong", bad, right=len(SERIALS) - len(bad), of=len(SERIALS))
