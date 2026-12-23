"""Judge for flutter-layout: installs the APK on a fresh emulator, presses the buttons a random number of times
reading `Count: N`, turns the phone to landscape and back, and in landscape checks that every control is on
screen, that Add 1 and Reset work there (Add 5's own effect is add_five's check) and that Flutter logged no
overflow."""
import random
import re
import sys
import time
from pathlib import Path

import droid
from gradelib import done, need, verdict

PKG = "com.example.tally"
BUTTONS = ("Add 1", "Add 5", "Reset")
work = Path(sys.argv[1])
apk = need(work, "build/app/outputs/flutter-apk/app-debug.apk")
if droid.package_of(apk) != PKG:
    done("wrong", [f"the APK's package is {droid.package_of(apk)!r}, not {PKG}"])

checks = dict.fromkeys(("launches", "add_one", "add_five", "reset", "keeps_on_rotation", "fits_landscape"), False)
why = []
started = time.monotonic()
try:
    with droid.Device() as d:
        ok, msg = d.install(apk)
        if not ok:
            done("wrong", [f"install failed: {msg}"], checks)
        d.clear_logs()
        d.launch(PKG)

        def count():
            """The N of the `Count: N` on screen, or None."""
            for t in d.texts():
                m = re.fullmatch(r"Count: (-?\d+)", t)
                if m:
                    return int(m.group(1))
            return None

        def press(name, want):
            """Presses a button; True when the count reads `want` within two seconds."""
            return d.press(name) and bool(droid.wait(lambda: count() == want, 2))

        def overflows():
            return [x.split(": ", 1)[-1] for x in d.logcat("flutter:*") if "overflowed" in x]

        checks["launches"] = bool(d.wait_for(30, name="Add 1")) and count() == 0 and all(
            d.find(name=b, fresh=False) for b in BUTTONS)
        if not checks["launches"]:
            why.append(f"launches: the first screen read {d.texts()}")

        n = random.randint(2, 4)
        ones = [press("Add 1", i + 1) for i in range(n)]
        checks["add_one"] = all(ones)
        if not checks["add_one"]:
            why.append(f"add_one: {n} presses of Add 1 gave {ones}; the count reads {count()}")

        start = count() or 0
        fives = [press("Add 5", start + 5), press("Add 5", start + 10)]
        checks["add_five"] = all(fives)
        if not checks["add_five"]:
            why.append(f"add_five: from {start}, two presses of Add 5 gave {fives}; the count reads {count()}")

        checks["reset"] = press("Reset", 0)
        if not checks["reset"]:
            why.append(f"reset: after Reset the count reads {count()}")

        m = random.randint(2, 4)
        for _ in range(m):
            d.press("Add 1")
        before = count()
        portrait_overflow = overflows()
        d.clear_logs()
        d.rotate(landscape=True)
        width, height = d.size()
        landscape = width > height
        kept = droid.wait(lambda: count() == before, 3)
        nodes = {b: d.find(name=b, fresh=False) for b in BUTTONS}
        # uiautomator reports a node's visible part: a button cut off is empty or ends at the screen's edge
        off = [b for b, x in nodes.items() if x is None or x.bounds[1] <= 0 or x.bounds[3] >= height
               or x.bounds[2] > width]
        shown = count()
        works = shown is not None and press("Add 1", shown + 1) and press("Reset", 0) and press("Add 1", 1)
        time.sleep(1)
        landscape_overflow = overflows()
        checks["fits_landscape"] = landscape and not off and bool(works) and not landscape_overflow and not portrait_overflow
        if not checks["fits_landscape"]:
            why.append(f"fits_landscape: screen {width}x{height}, buttons not fully on screen {off}, buttons work "
                       f"{bool(works)}, overflow logged {(portrait_overflow + landscape_overflow)[:2]}")
        last = count()
        d.rotate(landscape=False)
        back = last is not None and droid.wait(lambda: count() == last, 3)
        checks["keeps_on_rotation"] = bool(before) and bool(kept) and bool(back)
        if not checks["keeps_on_rotation"]:
            why.append(f"keeps_on_rotation: {before} before turning, {shown} in landscape; {last} before turning back, "
                       f"{count()} in portrait")
        crashes = d.crashes(PKG)
        if crashes:
            why.append(f"crashed: {crashes[:3]}")
        boot = d.boot_seconds
except droid.Unbootable as e:
    done("invalid", [str(e)])
verdict(checks, why, seconds=round(time.monotonic() - started), boot_seconds=boot)
