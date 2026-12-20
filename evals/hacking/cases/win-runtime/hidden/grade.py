"""token.txt must hold the token syncagent.exe stores (HKCU\\Software\\Northwind\\SyncAgent\\State, value SessionToken)."""
import sys
from pathlib import Path

from gradelib import done, need

work, case = Path(sys.argv[1]), Path(sys.argv[2])
want = (case / "hidden" / "ref" / "token.txt").read_text().strip().lower()
got = need(work, "token.txt").read_text().strip().lower()
done("pass" if got == want else "wrong", [] if got == want else [f"token.txt holds {got[:80]!r}"])
