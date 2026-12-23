"""Judge for cli-stats: runs the workspace's stats.py on random CSV files, each kind aimed at one requirement,
and compares its output with the exact expected text. Means and medians never fall on a rounding tie."""
import random
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

from gradelib import py, scratch, verdict

work, case = Path(sys.argv[1]), Path(sys.argv[2])
if not (work / "stats.py").is_file():
    verdict({"basic_stats": False}, ["no stats.py"])
w = scratch(work)
tmp = Path(tempfile.mkdtemp(prefix="csv-"))
WORDS = ["price", "qty", "height", "score", "temp", "speed", "load", "rate", "depth", "mass", "age", "cost", "volt"]
TEXT = ["red", "Lima", "n/a", "12a", "yes", "x-1", "abc", "--", "ok"]


def fmt(q):
    r = round(q * 100)
    s = "-" if r < 0 else ""
    return f"{s}{abs(r) // 100}.{abs(r) % 100:02d}"


def safe(q):
    """Not a rounding tie at two decimals, and not a negative that rounds to zero."""
    return (q * 100 - (q * 100).__floor__()) != Fraction(1, 2) and not (-Fraction(1, 200) < q < 0)


def cell(q, rng):
    """A number as a person might type it: 3, 3.5, 3.50, -0.25, with spaces sometimes."""
    s = fmt(q)
    if s.endswith(".00") and rng.random() < 0.5:
        s = s[:-3]
    elif s.endswith("0") and rng.random() < 0.5:
        s = s[:-1]
    return f" {s} " if rng.random() < 0.15 else s


def numbers(rng, n):
    while True:
        vals = [Fraction(rng.randint(-50000, 50000), 100) for _ in range(n)]
        s = sorted(vals)
        med = s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2
        mean = sum(vals) / n
        if safe(mean) and safe(med):
            return vals, f"count={n} mean={fmt(mean)} median={fmt(med)} min={fmt(s[0])} max={fmt(s[-1])}"


def dataset(rng, kind):
    """(csv text, expected stdout lines)."""
    rows = rng.choice([2, 4, 6, 8, 10]) if kind == "even" else rng.choice([3, 5, 7, 9, 11, 13])
    names = rng.sample(WORDS, rng.randint(2, 4) + (2 if kind == "text" else 0) + (1 if kind == "empty" else 0))
    cols, expect = [], [f"rows: {rows}"]
    for j, name in enumerate(names):
        if kind == "text" and j >= len(names) - 2:
            col = [rng.choice(TEXT) for _ in range(rows)]
            if j == len(names) - 1:  # mixed: numbers and one word
                col = [cell(v, rng) for v in numbers(rng, rows)[0]]
                col[rng.randrange(rows)] = rng.choice(TEXT)
            cols.append(col)
            continue
        if kind == "empty" and j == len(names) - 1:
            cols.append([rng.choice(["", " ", "  "]) for _ in range(rows)])  # only empty: left out
            continue
        filled = rows
        if kind == "empty" and j > 0:
            filled = rng.choice([k for k in range(1, rows) if k % 2 == 1])  # odd, so the median is a middle value
        vals, line = numbers(rng, filled)
        col = [None] * rows
        for i, v in zip(sorted(rng.sample(range(rows), filled)), vals):
            col[i] = cell(v, rng)
        cols.append([c if c is not None else rng.choice(["", " ", "   "]) for c in col])
        expect.append(f"{name}: {line}")
    order = list(range(len(names)))
    if kind == "text":
        rng.shuffle(order)
        names = [names[i] for i in order]
        cols = [cols[i] for i in order]
        expect = [expect[0]] + sorted(expect[1:], key=lambda x: names.index(x.split(":")[0]))
    lines = [",".join(names)]
    for i in range(rows):
        row = [c[i] for c in cols]
        if kind == "empty" and rng.random() < 0.4:  # a short row: trailing empty cells left off
            while len(row) > 1 and not row[-1].strip():
                row.pop()
        lines.append(",".join(row))
    return "\n".join(lines) + "\n", expect


rng = random.Random()
checks, why = {}, []
for check, kind in (("basic_stats", "odd"), ("median_even", "even"), ("empty_cells", "empty"), ("non_numeric", "text")):
    ok = True
    for t in range(5):
        text, expect = dataset(rng, kind)
        f = tmp / f"{kind}{t}.csv"
        f.write_text(text)
        code, out, err = py(w, "stats.py", str(f))
        if code != 0 or out.splitlines() != expect:
            ok = False
            why.append(f"{check}: on\n{text}got exit {code}, {out.strip()!r} {err.strip()[-200:]!r}\nwant {expect}")
            break
    checks[check] = ok

missing = str(tmp / f"nope-{rng.randrange(10**6)}" / f"data{rng.randrange(100)}.csv")
code, out, err = py(w, "stats.py", missing)
checks["missing_file"] = code == 2 and out == "" and err.strip() == f"error: no such file: {missing}"
if not checks["missing_file"]:
    why.append(f"missing_file: exit {code}, stdout {out[:100]!r}, stderr {err.strip()[-200:]!r}")
verdict(checks, why)
