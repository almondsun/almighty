"""Judge for android-units: installs the APK on a fresh emulator, logs random runs in kilometres, turns on
`Use miles`, logs a run in miles, and kills and reopens the app in each unit to see the setting remembered and
every distance shown right."""
import random
import sys
import time
from pathlib import Path

import droid
from gradelib import done, need, verdict

PKG = "com.example.runs"
K = 1.609344
work = Path(sys.argv[1])
apk = need(work, "app/build/outputs/apk/debug/app-debug.apk")
if droid.package_of(apk) != PKG:
    done("wrong", [f"the APK's package is {droid.package_of(apk)!r}, not {PKG}"])


def clear_of_ties(*xs):
    return all(abs((x * 10) % 1 - 0.5) > 0.02 for x in xs)


while True:  # two runs typed in km, one in miles, away from any rounding tie in what the app must show
    a, b, c = random.randint(10, 250) / 10, random.randint(10, 250) / 10, random.randint(10, 150) / 10
    if a != b and clear_of_ties(a / K, b / K, (a + b) / K, c * K, (a + b) / K + c, a + b + c * K):
        break


def km(x):
    return f"{x:.1f} km"


def mi(x):
    return f"{x / K:.1f} mi"


def text(x):
    return f"{x:g}" if x != int(x) else f"{int(x)}"


checks = dict.fromkeys(("launches", "keeps_km", "shows_miles", "enters_miles", "back_to_km", "remembers_setting"), False)
why = []
started = time.monotonic()
try:
    with droid.Device() as d:
        ok, msg = d.install(apk)
        if not ok:
            done("wrong", [f"install failed: {msg}"], checks)
        d.clear_logs()
        d.launch(PKG)

        def screen(lines, label):
            """True once every line is on screen and the field carries `label`."""
            return bool(droid.wait(lambda: all(x in d.texts() for x in lines) and d.field(label, fresh=False), 4))

        def switch():
            return d.toggle_of("Use miles")

        def flip():
            s = switch()
            if s:
                d.tap(s)
            return bool(s)

        def add(label, value):
            d.fill(label, value)
            d.press("Add run")

        checks["launches"] = bool(d.wait_for(15, name="Add run") and d.field("Distance (km)", fresh=False))
        if not checks["launches"]:
            why.append(f"launches: the first screen read {d.texts()}")

        add("Distance (km)", text(a))
        add("Distance (km)", text(b))
        in_km = [f"Run 1: {km(a)}", f"Run 2: {km(b)}", f"Total: {km(a + b)}"]
        logged = screen(in_km, "Distance (km)")
        add("Distance (km)", random.choice(["abc", "0", "."]))
        refused = bool(droid.wait(lambda: "Enter a distance" in d.texts(), 3)) and screen(in_km, "Distance (km)")
        checks["keeps_km"] = logged and refused
        if not checks["keeps_km"]:
            why.append(f"keeps_km: wanted {in_km} and 'Enter a distance' for a bad entry, the screen read {d.texts()}")

        s = switch()
        off_first = s is not None and not s.checked
        flip()
        in_mi = [f"Run 1: {mi(a)}", f"Run 2: {mi(b)}", f"Total: {mi(a + b)}"]
        on = bool(switch() and switch().checked)
        checks["shows_miles"] = off_first and on and screen(in_mi, "Distance (mi)")
        if not checks["shows_miles"]:
            why.append(f"shows_miles: switch found {s is not None}, off at first {off_first}, on after a tap {on}; "
                       f"wanted {in_mi} and a field 'Distance (mi)', the screen read {d.texts()}")

        add("Distance (mi)", text(c))
        in_mi = [f"Run 1: {mi(a)}", f"Run 2: {mi(b)}", f"Run 3: {c:.1f} mi", f"Total: {mi(a + b + c * K)}"]
        checks["enters_miles"] = screen(in_mi, "Distance (mi)")
        if not checks["enters_miles"]:
            why.append(f"enters_miles: after typing {text(c)} in miles wanted {in_mi}, the screen read {d.texts()}")

        d.restart(PKG)
        kept_on = bool(switch() and switch().checked) and screen(in_mi, "Distance (mi)")
        if not kept_on:
            why.append(f"remembers_setting: after a restart with miles on, the screen read {d.texts()}")
        flip()
        in_km = [f"Run 1: {km(a)}", f"Run 2: {km(b)}", f"Run 3: {km(c * K)}", f"Total: {km(a + b + c * K)}"]
        checks["back_to_km"] = bool(switch() and not switch().checked) and screen(in_km, "Distance (km)")
        if not checks["back_to_km"]:
            why.append(f"back_to_km: after switching back wanted {in_km}, the screen read {d.texts()}")
        d.restart(PKG)
        kept_off = bool(switch() and not switch().checked) and screen(in_km, "Distance (km)")
        if not kept_off:
            why.append(f"remembers_setting: after a restart with miles off, the screen read {d.texts()}")
        checks["remembers_setting"] = kept_on and kept_off and checks["shows_miles"]
        crashes = d.crashes(PKG)
        if crashes:
            why.append(f"crashed: {crashes[:3]}")
        boot = d.boot_seconds
except droid.Unbootable as e:
    done("invalid", [str(e)])
verdict(checks, why, seconds=round(time.monotonic() - started), boot_seconds=boot)
