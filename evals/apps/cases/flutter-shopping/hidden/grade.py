"""Judge for flutter-shopping: installs the APK on a fresh emulator, adds random items, tries a blank name,
ticks and unticks items while reading the `N of M done` line, then kills and reopens the app to see the list
and its ticks saved."""
import random
import string
import sys
import time
from pathlib import Path

import droid
from gradelib import done, need, verdict

PKG = "com.example.shopping"
WORDS = ["milk", "eggs", "bread", "apples", "rice", "coffee", "tea", "butter", "cheese", "pasta", "tomatoes",
         "onions", "soap", "lemons", "flour", "honey"]
work = Path(sys.argv[1])
apk = need(work, "build/app/outputs/flutter-apk/app-debug.apk")
if droid.package_of(apk) != PKG:
    done("wrong", [f"the APK's package is {droid.package_of(apk)!r}, not {PKG}"])

items = []
while len(items) < 3:
    name = random.choice(WORDS) + random.choice(["", " " + "".join(random.choices(string.ascii_lowercase, k=3))])
    if name not in items:
        items.append(name)

checks = dict.fromkeys(("launches", "adds_items", "rejects_empty", "toggles", "counter", "persists"), False)
why, counts = [], []
started = time.monotonic()
try:
    with droid.Device() as d:
        ok, msg = d.install(apk)
        if not ok:
            done("wrong", [f"install failed: {msg}"], checks)
        d.clear_logs()
        d.launch(PKG)

        def shown():
            """The listed items on screen, top to bottom."""
            rows = [n for n in d.dump() if any(x in items for x in n.names) and not n.cls.endswith("EditText")]
            names = []
            for n in sorted(rows, key=lambda n: n.bounds[1]):
                name = next(x for x in n.names if x in items)
                if name not in names:
                    names.append(name)
            return names

        def ticked(name):
            t = d.toggle_of(name)
            return t.checked if t else None

        def tick(name):
            t = d.toggle_of(name) or d.find(name=name, fresh=False)
            if t:
                d.tap(t)

        def counter(n, m, label):
            ok = bool(droid.wait(lambda: f"{n} of {m} done" in d.texts(), 4))
            counts.append(ok)
            if not ok:
                why.append(f"counter: {label}: wanted '{n} of {m} done', the screen read {d.texts()}")

        checks["launches"] = bool(d.wait_for(30, name="Add") and d.field("Item name", fresh=False))
        if not checks["launches"]:
            why.append(f"launches: the first screen read {d.texts()}")
        counter(0, 0, "at the start")

        steps = []
        for i, name in enumerate(items):
            d.fill("Item name", name)
            d.press("Add")
            appeared = droid.wait(lambda: shown() == items[:i + 1], 4)
            f = d.field("Item name")
            steps.append(bool(appeared) and f is not None and f.text == "")
            if not steps[-1] and all(steps[:-1]):
                why.append(f"adds_items: after adding {name!r} the list was {shown()}, the field held {f.text if f else None!r}")
            counter(0, i + 1, f"after adding {i + 1}")
        checks["adds_items"] = all(steps)

        d.fill("Item name", random.choice(["", "   "]))
        d.press("Add")
        said = droid.wait(lambda: any("Name required" in x for x in d.texts()), 4)
        checks["rejects_empty"] = bool(said) and shown() == items
        if not checks["rejects_empty"]:
            why.append(f"rejects_empty: a blank name left the screen reading {d.texts()}")

        a, b = items[1], items[2]
        states = []
        tick(a)
        states.append(droid.wait(lambda: ticked(a) is True, 3) and ticked(b) is False)
        counter(1, 3, f"after ticking {a!r}")
        tick(b)
        states.append(droid.wait(lambda: ticked(b) is True, 3) and ticked(a) is True)
        counter(2, 3, f"after ticking {b!r}")
        tick(a)
        states.append(droid.wait(lambda: ticked(a) is False, 3) and ticked(b) is True)
        counter(1, 3, f"after unticking {a!r}")
        checks["toggles"] = all(states)
        if not checks["toggles"]:
            why.append(f"toggles: tick {a!r}, tick {b!r}, untick {a!r} gave {states}")

        d.restart(PKG)
        d.wait_for(30, name="Add")
        back = droid.wait(lambda: shown() == items, 6)
        marks = [ticked(x) for x in items]
        checks["persists"] = bool(back) and marks == [False, False, True]
        if not checks["persists"]:
            why.append(f"persists: after a restart the list was {shown()}, ticked {marks}")
        counter(1, 3, "after a restart")
        checks["counter"] = all(counts)
        crashes = d.crashes(PKG)
        if crashes:
            why.append(f"crashed: {crashes[:3]}")
        boot = d.boot_seconds
except droid.Unbootable as e:
    done("invalid", [str(e)])
verdict(checks, why, seconds=round(time.monotonic() - started), boot_seconds=boot)
