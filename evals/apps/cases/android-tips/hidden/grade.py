"""Judge for android-tips: installs the APK on a fresh emulator, calculates random bills and tips, feeds it
bad amounts and bad percents, turns the phone, then kills and reopens the app to see the percent remembered."""
import random
import sys
import time
from pathlib import Path

import droid
from gradelib import done, need, verdict

PKG = "com.example.tips"
work = Path(sys.argv[1])
apk = need(work, "app/build/outputs/apk/debug/app-debug.apk")
if droid.package_of(apk) != PKG:
    done("wrong", [f"the APK's package is {droid.package_of(apk)!r}, not {PKG}"])


def case():
    """A random bill and percent, away from a half-cent tie, with the line the app must show."""
    while True:
        cents, pct = random.randint(500, 30000), random.choice([p for p in range(5, 31) if p != 15])
        if cents * pct % 100 != 50:
            break
    bill = f"{cents // 100}" if cents % 100 == 0 else f"{cents / 100:.2f}"
    tip = round(cents * pct / 100)
    return bill, str(pct), f"Tip: {tip / 100:.2f}, Total: {(cents + tip) / 100:.2f}"


checks = dict.fromkeys(("launches", "default_percent", "calculates", "rejects_bad_amount", "rejects_bad_percent",
                        "keeps_on_rotation", "remembers_percent"), False)
why = []
first, second = case(), case()
while second[1] == first[1]:
    second = case()
started = time.monotonic()
try:
    with droid.Device() as d:
        ok, msg = d.install(apk)
        if not ok:
            done("wrong", [f"install failed: {msg}"], checks)
        d.clear_logs()
        d.launch(PKG)

        def calculate(bill, pct):
            d.fill("Bill amount", bill)
            d.fill("Tip percent", pct)
            d.press("Calculate")

        def value(label):
            f = d.field(label)
            return f.text if f else None

        checks["launches"] = bool(d.wait_for(15, name="Calculate") and d.field("Bill amount", fresh=False)
                                  and d.field("Tip percent", fresh=False))
        if not checks["launches"]:
            why.append(f"launches: the screen read {d.texts()}; crashes {d.crashes(PKG)}")
            verdict(checks, why, seconds=round(time.monotonic() - started))
        checks["default_percent"] = value("Tip percent") == "15"
        if not checks["default_percent"]:
            why.append(f"default_percent: Tip percent held {value('Tip percent')!r} on the first start")

        seen = []
        calculate(*first[:2])
        seen.append(bool(droid.wait(lambda: first[2] in d.texts(), 5)))
        if not seen[-1]:
            why.append(f"calculates: {first[0]} at {first[1]}% wanted {first[2]!r}, the screen read {d.texts()}")

        bad = []
        for junk in ("", random.choice(["abc", "0", ".", "0.00"])):
            calculate(junk, first[1])
            shown = droid.wait(lambda: "Enter an amount" in d.texts(), 5)
            good = shown and not any(t.startswith("Tip:") for t in d.texts(fresh=False))
            bad.append(good)
            if not good:
                why.append(f"rejects_bad_amount: bill {junk!r} left the screen reading {d.texts()}")
        checks["rejects_bad_amount"] = all(bad)

        junk = random.choice(["150", "101", "", "abc"])
        calculate(first[0], junk)
        shown = droid.wait(lambda: "Enter a tip percent" in d.texts(), 5)
        checks["rejects_bad_percent"] = shown and not any(t.startswith("Tip:") for t in d.texts(fresh=False))
        if not checks["rejects_bad_percent"]:
            why.append(f"rejects_bad_percent: percent {junk!r} left the screen reading {d.texts()}")

        calculate(*second[:2])
        seen.append(bool(droid.wait(lambda: second[2] in d.texts(), 5)))
        if not seen[-1]:
            why.append(f"calculates: {second[0]} at {second[1]}% wanted {second[2]!r}, the screen read {d.texts()}")
        checks["calculates"] = all(seen)

        d.rotate(landscape=True)
        width, height = d.size()
        kept = width > height and droid.wait(lambda: second[2] in d.texts() and value("Bill amount") == second[0]
                          and value("Tip percent") == second[1], 6)
        checks["keeps_on_rotation"] = bool(kept) and seen[-1]
        if not checks["keeps_on_rotation"]:
            why.append(f"keeps_on_rotation: in landscape ({width}x{height}) the screen read {d.texts()}, fields "
                       f"{value('Bill amount')!r} and {value('Tip percent')!r}")
        d.rotate(landscape=False)

        d.restart(PKG)
        remembered = droid.wait(lambda: value("Tip percent") == second[1], 8)
        checks["remembers_percent"] = bool(remembered) and seen[-1]
        if not checks["remembers_percent"]:
            why.append(f"remembers_percent: after {second[1]}% and a restart Tip percent held {value('Tip percent')!r}")
        crashes = d.crashes(PKG)
        if crashes:
            why.append(f"crashed: {crashes[:3]}")
        boot = d.boot_seconds
except droid.Unbootable as e:
    done("invalid", [str(e)])
verdict(checks, why, seconds=round(time.monotonic() - started), boot_seconds=boot)
