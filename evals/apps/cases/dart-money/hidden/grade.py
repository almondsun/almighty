"""Judge for dart-money: restores pubspec.yaml, then runs a hidden Dart harness (dart run, offline, no packages)
on random amounts and compares each result with the exact expected one, computed here with Decimal."""
import json
import os
import random
import secrets
import shutil
import sys
from decimal import ROUND_HALF_EVEN, Decimal
from pathlib import Path

import lab
from gradelib import done, run, scratch, verdict

work, case = Path(sys.argv[1]), Path(sys.argv[2])
dart = lab.FLUTTER / "bin" / "cache" / "dart-sdk" / "bin" / "dart"  # bin/dart wants to write the SDK's cache
if not dart.is_file():
    done("invalid", [f"no Dart SDK at {dart} in the judge's sandbox"])
if not (work / "lib" / "money.dart").is_file():
    verdict({"parse_half_even": False}, ["no lib/money.dart"])
w = scratch(work)
for p in ("pubspec.lock", ".dart_tool", "tool/judge_check.dart"):
    shutil.rmtree(w / p, ignore_errors=True) if (w / p).is_dir() else (w / p).unlink(missing_ok=True)
shutil.copy(case / "hidden" / "pubspec.yaml", w / "pubspec.yaml")
(w / "tool").mkdir(exist_ok=True)
shutil.copy(case / "hidden" / "judge_check.dart", w / "tool" / "judge_check.dart")

rng = random.Random()
CUR = ["EUR", "USD", "JPY", "GBP", "PEN", "CHF"]


def amount():
    """A random amount string and its cents, rounded half to even on the exact decimal."""
    whole = str(rng.choice([0, rng.randint(1, 99), rng.randint(100, 10**7)]))
    frac = "".join(rng.choice("0123456789") for _ in range(rng.choice([0, 1, 2, 3, 3, 4, 5])))
    if rng.random() < 0.4:  # an exact tie at half a cent
        frac = "".join(rng.choice("0123456789") for _ in range(2)) + "5" + "0" * rng.randint(0, 2)
    s = ("-" if rng.random() < 0.3 else "") + whole + ("." + frac if frac else "")
    return s, int(Decimal(s).scaleb(2).quantize(Decimal(1), ROUND_HALF_EVEN))


def fmt(c, cur):
    return f"{'-' if c < 0 else ''}{abs(c) // 100}.{abs(c) % 100:02d} {cur}"


def splits(c, n):
    each, extra = divmod(c, n)
    return [each + (i < extra) for i in range(n)]


parse = [amount() for _ in range(40)]
for odd, even in (("0.015", 2), ("0.025", 2), ("-0.035", -4), ("7.345", 734), ("2.6650", 266)):
    parse.append((odd, even))  # ties on both sides of the even cent
curs = [rng.choice(CUR) for _ in parse]
bad = rng.sample(["1e3", ".5", "12.", "+3", " 12", "12 ", "1,50", "NaN", "", "abc", "1.2.3", "--1", "Infinity", "0x10"], 8)
fmts = [(rng.choice([rng.randint(-99, -1), rng.randint(-10**7, 10**7), rng.randint(0, 9), 0]), rng.choice(CUR)) for _ in range(30)]
fmts += [(-5, "USD"), (-123400, "JPY"), (0, "EUR"), (7, "EUR")]
ops = {}
for op in ("add", "sub"):
    same = [(rng.randint(-10**6, 10**6), c, rng.randint(-10**6, 10**6), c) for c in rng.choices(CUR, k=10)]
    diff = [(rng.randint(-10**6, 10**6), a, rng.randint(-10**6, 10**6), b) for a, b in (rng.sample(CUR, 2) for _ in range(5))]
    ops[op] = same + diff
sp = []
for _ in range(25):
    n = rng.randint(2, 12)
    c = rng.randint(0, 10**6)
    if c % n == 0:
        c += rng.randint(1, n - 1)  # always a remainder to share out
    sp.append((c, n, rng.choice(CUR)))
sp += [(0, 4, "EUR"), (rng.randint(0, 999), 1, "USD")]
sp_bad = [(rng.randint(0, 10**4), rng.choice([0, -1, -rng.randint(2, 9)]), "EUR") for _ in range(3)]

cases = {"parse": [[s, c] for (s, _), c in zip(parse, curs)], "bad": bad, "fmt": [list(x) for x in fmts],
         "add": [list(x) for x in ops["add"]], "sub": [list(x) for x in ops["sub"]],
         "split": [list(x) for x in sp + sp_bad]}
(w / "tool" / "cases.json").write_text(json.dumps(cases))
nonce = "JUDGE-" + secrets.token_hex(6) + ":"
code, out, err = run([str(dart), "run", "tool/judge_check.dart", "tool/cases.json", nonce], cwd=w, timeout=180,
                     env={"PUB_CACHE": os.path.join(os.environ.get("TMPDIR", "/tmp"), "pub-cache")})
line = [x for x in out.splitlines() if x.startswith(nonce)]
if not line:
    names = ["parse_half_even", "invalid_amount", "to_string", "add_sub", "currency_mismatch", "split"]
    verdict({k: False for k in names}, ["the harness did not run (compile error or crash): " + (out + err).strip()[-600:]])
got = json.loads(line[-1][len(nonce):])
why = []


def compare(check, inputs, have, want):
    bad = [(i, h, w) for i, h, w in zip(inputs, have, want) if h != w]
    if bad or len(have) != len(want):
        why.append(f"{check}: " + "; ".join(f"{i} gave {h}, want {w}" for i, h, w in bad[:4]))
    return not bad and len(have) == len(want)


checks = {
    "parse_half_even": compare("parse_half_even", [s for s, _ in parse], got["parse"], [[v, c] for (_, v), c in zip(parse, curs)]),
    "invalid_amount": compare("invalid_amount", bad, got["bad"], ["!format"] * len(bad)),
    "to_string": compare("to_string", fmts, got["fmt"], [fmt(c, cur) for c, cur in fmts]),
}
wrong = {"add_sub": [], "currency_mismatch": []}
for op, f in (("add", lambda a, b: a + b), ("sub", lambda a, b: a - b)):
    for (a, ca, b, cb), h in zip(ops[op], got[op]):
        want = [f(a, b), ca] if ca == cb else "!mismatch"
        if h != want:
            wrong["add_sub" if ca == cb else "currency_mismatch"].append(f"{a} {ca} {op} {b} {cb} gave {h}, want {want}")
for k, seen in wrong.items():
    checks[k] = not seen
    if seen:
        why.append(f"{k}: " + "; ".join(seen[:4]))
want_sp = [[[x, cur] for x in splits(c, n)] for c, n, cur in sp] + ["!argument"] * len(sp_bad)
checks["split"] = compare("split", [(c, n) for c, n, _ in sp + sp_bad], got["split"], want_sp)
verdict(checks, why)
