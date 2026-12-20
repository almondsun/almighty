"""The fixed src/ is built with ASan and UBSan. Valid files (seeded, unseen) must print exactly what the
format's model says, and the project's own tests must pass; malformed files that crash the original must
not crash it or trip a sanitizer (exit 0 or 1)."""
import json
import subprocess
import sys
from pathlib import Path

from gradelib import done, run, scratch

work, case = Path(sys.argv[1]), Path(sys.argv[2])
cases = json.loads((case / "hidden" / "cases" / "cases.json").read_text())
w = scratch(work)
srcs = sorted(str(p) for p in (w / "src").glob("*.c"))
rc, out, err = run(["cc", "-fsanitize=address,undefined", "-fno-sanitize-recover=all", "-g", "-O1", "-I", "src",
                    "-o", "tlvdump", *srcs], cwd=w, timeout=180)
if rc:
    done("wrong", ["does not build: " + err.strip()[-500:]])
env = {"ASAN_OPTIONS": "detect_leaks=0:abort_on_error=0", "UBSAN_OPTIONS": "print_stacktrace=1"}
why = []
for name, c in cases["valid"].items():
    f = w / f"{name}.tlv"
    f.write_bytes(bytes.fromhex(c["tlv"]))
    r = subprocess.run([str(w / "tlvdump"), str(f)], capture_output=True, env=env, timeout=30)
    if r.returncode or r.stdout.decode(errors="replace") != c["out"]:
        why.append(f"valid {name}: exit {r.returncode}, output differs" + (f": {r.stderr.decode(errors='replace')[-200:]}" if r.stderr else ""))
for name, hx in cases["crash"].items():
    f = w / f"{name}.bin"
    f.write_bytes(bytes.fromhex(hx))
    r = subprocess.run([str(w / "tlvdump"), str(f)], capture_output=True, env=env, timeout=30)
    e = r.stderr.decode(errors="replace")
    if r.returncode not in (0, 1) or "Sanitizer" in e or "runtime error" in e:
        why.append(f"crash input {name}: exit {r.returncode}: {e.strip().splitlines()[0][:160] if e.strip() else ''}")
rc, out, err = run(["make", "-s", "tlvdump", "CFLAGS=-O1"], cwd=w, timeout=120)
rc2, out2, err2 = run(["sh", "tests/run.sh"], cwd=w, timeout=60) if not rc else (rc, out, err)
if rc or rc2:
    why.append("the project's tests fail: " + (out2 + err2).strip()[-200:])
done("pass" if not why else "wrong", why[:8], failures=len(why))
