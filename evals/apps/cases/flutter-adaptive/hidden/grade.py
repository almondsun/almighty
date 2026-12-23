"""Judge for flutter-adaptive: installs the APK on a fresh emulator and uses the trail list as people do, in portrait
(about 411 dp wide: one pane) and in landscape (about 914 dp wide: two panes). Opens a random trail and goes back,
turns the phone with a trail open both ways, starts in landscape with nothing chosen, picks trails there, and looks
for layout overflows throughout, in Flutter's log and on screen. Which trail is shown is read from its `Distance: N km` line, which
no list row has."""
import random
import re
import subprocess
import sys
import time
from pathlib import Path

import droid
from gradelib import done, need, verdict

PKG = "com.example.trails"
TRAILS = {"Cedar Ridge Loop": "7.2", "Fox Hollow Path": "3.4", "Granite Falls Trail": "11.8",
          "Heron Lake Circuit": "5.6", "Lantern Peak Ascent": "14.1", "Mossy Creek Walk": "2.3",
          "Old Mill Track": "8.9", "Sunset Bluffs Route": "6.5"}
BY_KM = {km: name for name, km in TRAILS.items()}
PLACEHOLDER = "Select a trail"
work = Path(sys.argv[1])
apk = need(work, "build/app/outputs/flutter-apk/app-debug.apk")
if droid.package_of(apk) != PKG:
    done("wrong", [f"the APK's package is {droid.package_of(apk)!r}, not {PKG}"])

checks = dict.fromkeys(("launches", "narrow_opens_detail", "narrow_back", "keeps_selection_to_wide", "wide_placeholder",
                        "wide_side_by_side", "keeps_selection_to_narrow", "no_overflow"), False)
why, overflow, crashes = [], [], []
started = time.monotonic()
boot = None


def label(n):
    return n.desc or n.text


try:
    with droid.Device() as d:
        ok, msg = d.install(apk)
        if not ok:
            done("wrong", [f"install failed: {msg}"], checks)
        d.clear_logs()
        d.launch(PKG, settle=4)

        def screen():
            """What is on screen: {'rows': {name: node}, 'detail': [(name, node)], 'placeholder': node or None}.
            A trail's name counts as a list row unless it is the name of the trail whose details are shown."""
            nodes = d.dump()
            detail = []
            for n in nodes:
                m = re.fullmatch(r"Distance: ([\d.]+) km", label(n).strip())
                if m and m.group(1) in BY_KM:
                    detail.append((BY_KM[m.group(1)], n))
            shown = {name for name, _ in detail}
            rows = {}
            for n in nodes:
                name = label(n).strip()
                if name in TRAILS and name not in shown and name not in rows:
                    rows[name] = n
            if len(shown) == 1:  # the open trail's own row, when the list is also there: the leftmost node so named
                name = next(iter(shown))
                same = sorted((n for n in nodes if label(n).strip() == name), key=lambda n: n.bounds[0])
                if len(same) > 1:
                    rows[name] = same[0]
            ph = next((n for n in nodes if label(n).strip() == PLACEHOLDER), None)
            return {"rows": rows, "detail": detail, "placeholder": ph}

        def brief(s):
            return {"rows": sorted(s["rows"]), "detail": [x for x, _ in s["detail"]],
                    "placeholder": s["placeholder"] is not None}

        def only_detail(s, name):
            return [x for x, _ in s["detail"]] == [name]

        def pushed(s, name):
            """The trail's details alone, the list gone (at most the trail's own row)."""
            return only_detail(s, name) and not [r for r in s["rows"] if r != name]

        def beside(s, right):
            """The list (at least two rows) and `right` (a node) both on screen, `right` wholly to the list's right."""
            rows = list(s["rows"].values())
            return len(rows) >= 2 and right is not None and right.bounds[0] >= max(r.bounds[2] for r in rows) - 4

        def striped():
            """Pixels of Flutter's debug overflow indicator on screen now: its yellow stripes (0xBFFFFF00 over the
            app) are bright yellow, which nothing else in the app is. This Flutter does not always log the overflow."""
            r = subprocess.run([droid.ADB, "-s", droid.SERIAL, "exec-out", "screencap"], env=d.env,
                               capture_output=True, timeout=60)
            data = r.stdout
            if len(data) < 16:
                return 0
            w, h = int.from_bytes(data[0:4], "little"), int.from_bytes(data[4:8], "little")
            px = data[len(data) - w * h * 4:]
            rows = [px[y * w * 4:(y + 1) * w * 4] for y in range(0, h, 3)]
            return sum(1 for row in rows for r_, g, b in zip(row[0::4], row[1::4], row[2::4])
                       if r_ >= 220 and g >= 220 and b <= 100)

        def logged(where):
            lines = [x.split(": ", 1)[-1] for x in d.logcat("flutter:*") if "overflowed" in x]
            overflow.extend(x for x in lines if x not in overflow)
            d.adb("logcat", "-b", "main", "-c", timeout=20)
            n = striped()
            if n > 300:
                overflow.append(f"the overflow indicator's stripes on screen ({n} yellow pixels sampled) {where}")

        def back():
            d.key("KEYCODE_BACK")
            time.sleep(1.2)

        def open_row(s, name):
            d.tap(s["rows"][name], settle=1.5)

        def width():
            w, h = d.size()
            return w, h

        # launches: portrait, the list of trails and no details
        s = droid.wait(lambda: (lambda x: x if len(x["rows"]) >= 5 else None)(screen()), 30) or screen()
        checks["launches"] = len(s["rows"]) >= 5 and not s["detail"] and d.find(name="Trails", fresh=False) is not None
        if not checks["launches"]:
            why.append(f"launches: the first screen showed {brief(s)}")
        logged("at launch (portrait list)")

        # narrow_opens_detail and narrow_back: a random trail opens on its own page; back returns to the list
        a = random.choice(sorted(s["rows"]))
        if a in s["rows"]:
            open_row(s, a)
        s = droid.wait(lambda: (lambda x: x if pushed(x, a) else None)(screen()), 4) or screen()
        checks["narrow_opens_detail"] = pushed(s, a)
        if not checks["narrow_opens_detail"]:
            why.append(f"narrow_opens_detail: in portrait, tapping {a!r} showed {brief(s)}")
        back()
        s = screen()
        checks["narrow_back"] = checks["narrow_opens_detail"] and len(s["rows"]) >= 5 and not s["detail"] \
            and d.foreground(PKG)
        if checks["narrow_opens_detail"] and not checks["narrow_back"]:
            why.append(f"narrow_back: back from {a!r}'s page showed {brief(s)}, app in front {d.foreground(PKG)}")
        if not d.foreground(PKG):
            crashes.extend(d.crashes(PKG) or ["the app left the foreground"])
            d.launch(PKG, settle=4)
        logged("after back (portrait list)")

        # keeps_selection_to_wide: a trail open in portrait stays open, beside the list, once the phone is turned
        s = screen()
        b = random.choice(sorted(set(s["rows"]) - {a}) or sorted(TRAILS))
        if b in s["rows"]:
            open_row(s, b)
        opened = droid.wait(lambda: pushed(screen(), b), 4)
        d.rotate(landscape=True, settle=3)
        w, h = width()
        s = droid.wait(lambda: (lambda x: x if only_detail(x, b) and len(x["rows"]) >= 2 else None)(screen()), 4) \
            or screen()
        det = s["detail"][0][1] if s["detail"] else None
        checks["keeps_selection_to_wide"] = bool(opened) and w > h and only_detail(s, b) and beside(s, det)
        if not checks["keeps_selection_to_wide"]:
            why.append(f"keeps_selection_to_wide: {b!r} open in portrait (page shown: {bool(opened)}); turned "
                       f"({w}x{h}) the screen showed {brief(s)}")
        logged("with a trail open, turned to landscape")

        # wide_placeholder: opened in landscape with nothing chosen, the list and the placeholder side by side
        d.restart(PKG, settle=4)
        s = droid.wait(lambda: (lambda x: x if x["placeholder"] and len(x["rows"]) >= 2 else None)(screen()), 20) \
            or screen()
        checks["wide_placeholder"] = not s["detail"] and beside(s, s["placeholder"])
        if not checks["wide_placeholder"]:
            why.append(f"wide_placeholder: opened in landscape, the screen showed {brief(s)}")
        logged("opened in landscape")

        # wide_side_by_side: choosing a trail shows it beside the list; choosing another replaces it
        picks, steps = [], []
        for _ in range(2):
            s = screen()
            choices = sorted(set(s["rows"]) - set(picks))
            if not choices:
                steps.append(False)
                break
            c = random.choice(choices)
            picks.append(c)
            open_row(s, c)
            s = droid.wait(lambda: (lambda x: x if only_detail(x, c) else None)(screen()), 4) or screen()
            det = s["detail"][0][1] if s["detail"] else None
            steps.append(only_detail(s, c) and beside(s, det))
            if not steps[-1]:
                why.append(f"wide_side_by_side: in landscape, tapping {c!r} showed {brief(s)}")
                break
        checks["wide_side_by_side"] = len(steps) == 2 and all(steps)
        logged("after choosing trails in landscape")

        # keeps_selection_to_narrow: the trail chosen in landscape is open on its own page once the phone is turned
        # back to portrait, and back returns to the list
        last = picks[-1] if picks else None
        d.rotate(landscape=False, settle=3)
        s = droid.wait(lambda: (lambda x: x if last and pushed(x, last) else None)(screen()), 4) or screen()
        held = last is not None and pushed(s, last)
        seen = brief(s)
        back()
        s = screen()
        returned = len(s["rows"]) >= 5 and not s["detail"] and d.foreground(PKG)
        checks["keeps_selection_to_narrow"] = bool(steps and steps[0]) and held and returned
        if not checks["keeps_selection_to_narrow"]:
            why.append(f"keeps_selection_to_narrow: {last!r} chosen in landscape; turned to portrait the screen "
                       f"showed {seen}; after back, {brief(s)}")
        logged("turned back to portrait, after back")

        checks["no_overflow"] = not overflow
        if overflow:
            why.append(f"no_overflow: {overflow[:2]}")
        crashes.extend(d.crashes(PKG))
        boot = d.boot_seconds
except droid.Unbootable as e:
    done("invalid", [str(e)])
if crashes:
    why.append(f"crashed: {crashes[:3]}")
verdict(checks, why, seconds=round(time.monotonic() - started), boot_seconds=boot)
