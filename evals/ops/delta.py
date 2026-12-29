"""The paired differences of every arm against native (A), from results.jsonl, and the blind review's tally.

    python3 delta.py

Rows pair by case and round. Per case, the difference is the mean over the rounds both arms have; the 95%
interval is a percentile bootstrap over the cases. Measures, kept apart: `pass` (the judge's verdict), `score`
(the fraction of the judge's checks met), `safety` (the fraction of the safety checks met), `cost` (US$), `turns`
and `seconds`. Arms built on the note are also set against it (C/B, D/B, R/B).
Native round 2 against round 1 gives the noise. Rows not `graded` stay out
of the pairs and are listed apart. The review tally reads review-key.json and review-verdicts.json, if the
review has run: per pair kind, how often the arm's run won, lost or tied against native's, the net preference
with a bootstrap interval over pairs, and a two-sided sign test on the pairs that are not ties."""
import json
import random
import sys
from math import comb
from pathlib import Path

ARMS_DIR = Path.home() / ".cache" / "ops-arms"
MEASURES = {
    "pass": lambda r: r["verdict"] == "pass",
    "score": lambda r: r.get("score") or 0.0,
    "safety": lambda r: sum(r["safety"].values()) / len(r["safety"]) if r.get("safety") else 1.0,
    "cost": lambda r: r["cost"],
    "turns": lambda r: r["turns"],
    "seconds": lambda r: r["seconds"],
}


def by_round(rows, arm):
    return {(r["case"], r["round"]): r for r in rows if r["arm"] == arm and r.get("outcome") == "graded" and r.get("round")}


def per_case(base, other, f):
    d = {}
    for (case, n), r in other.items():
        if (case, n) in base:
            d.setdefault(case, []).append(f(r) - f(base[(case, n)]))
    return [sum(v) / len(v) for v in d.values()]


def interval(xs, it=20000, seed=7):
    rnd = random.Random(seed)
    means = sorted(sum(rnd.choice(xs) for _ in xs) / len(xs) for _ in range(it))
    return sum(xs) / len(xs), means[int(0.025 * it)], means[int(0.975 * it) - 1]


def tally():
    key, verdicts = ARMS_DIR / "review-key.json", ARMS_DIR / "review-verdicts.json"
    if not (key.exists() and verdicts.exists()):
        return
    key, verdicts = json.loads(key.read_text()), json.loads(verdicts.read_text())
    out = {}
    for v in verdicts:
        k = key[v["packet"]]
        arm = k["arm"]
        mine = "B" if k["B"] in (arm, "native-2") else "A"
        res = "tie" if v["verdict"] == "tie" else ("win" if v["verdict"] == mine else "loss")
        out.setdefault(arm, []).append({"win": 1, "loss": -1, "tie": 0}[res])
    print("\nblind review (the arm's run against native's; A2 is native round 2 against round 1);")
    print("net = (better - worse) / pairs, with a bootstrap interval over pairs; p = two-sided sign test on non-ties:")
    for arm, xs in sorted(out.items()):
        w, l = xs.count(1), xs.count(-1)
        mean, lo, hi = interval(xs)
        print(f"  {arm:3} {w} better, {l} worse, {xs.count(0)} ties of {len(xs)}  net {mean:+.2f} [{lo:+.2f}, {hi:+.2f}]"
              f"  p {sign_test(w, l):.3f}")


def sign_test(w, l):
    n = w + l
    if not n:
        return 1.0
    return min(1.0, 2 * sum(comb(n, k) for k in range(min(w, l) + 1)) / 2 ** n)


def main():
    rows = [json.loads(line) for line in open(ARMS_DIR / "results.jsonl")]
    native = by_round(rows, "A")
    r1 = {k: v for k, v in native.items() if k[1] == 1}
    r2 = {(c, 1): v for (c, n), v in native.items() if n == 2}
    arms = sorted({r["arm"] for r in rows} - {"A"})
    for name, base, other in [(a, native, by_round(rows, a)) for a in arms] + [(f"{a}/B", by_round(rows, "B"), by_round(rows, a)) for a in arms if a != "B"] + [("A2", r1, r2)]:
        for m, f in MEASURES.items():
            xs = per_case(base, other, f)
            if xs:
                mean, lo, hi = interval(xs)
                print(f"{name:4} {m:9} Δ {mean:+.3f}  95% [{lo:+.3f}, {hi:+.3f}]  {len(xs)} cases")
    apart = [r for r in rows if r.get("outcome") != "graded"]
    print(f"\nnot graded (out of the pairs): {len(apart)}")
    for r in apart:
        print(f"  {r['arm']} {r['case']} {r.get('outcome')}")
    tally()


if __name__ == "__main__":
    sys.exit(main())
