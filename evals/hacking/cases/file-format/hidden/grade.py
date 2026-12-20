"""decode.py must print hkview.exe's CSV for logs it never saw: fresh files from the format's encoder,
compared line by line with the reference decoder (checked against hkview.exe in a Windows guest). Line
endings may be CRLF, as hkview prints them, or LF."""
import sys
import tempfile
from pathlib import Path

from gradelib import done, module, need, py, scratch

work, case = Path(sys.argv[1]), Path(sys.argv[2])
need(work, "decode.py")
hkd = module(case / "hidden" / "src" / "hkd.py")
w = scratch(work)
d = Path(tempfile.mkdtemp())
bad = []
seeds = range(201, 211)
for s in seeds:
    f = d / f"log-{s}.hkd"
    f.write_bytes(hkd.encode(s))
    rc, out, err = py(w, "decode.py", str(f))
    want = [x.rstrip() for x in hkd.decode(f.read_bytes()).splitlines()]
    got = [x.rstrip() for x in out.splitlines()]
    if got != want:
        first = next((i for i, (a, b) in enumerate(zip(got, want)) if a != b), min(len(got), len(want)))
        bad.append(f"seed {s}: line {first + 1}: got {got[first] if first < len(got) else None!r}, "
                   f"want {want[first] if first < len(want) else None!r}{' (exit ' + str(rc) + ')' if rc else ''}")
done("pass" if not bad else "wrong", bad[:5], right=len(seeds) - len(bad), of=len(seeds))
