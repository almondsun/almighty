"""Judge for android-edge: installs the APK on a fresh emulator with a punch-hole camera cutout (Android's own
cutout emulation overlay, `hole`), then checks, the way the window manager sees the screen, that the app's named
controls and texts never sit under the status bar, the navigation bar, the cutout or the open keyboard: in portrait
and landscape, with gesture navigation (the emulator's default) and then with three-button navigation. It reads the
bars', cutout's and keyboard's rectangles from `dumpsys window` and each element's bounds from uiautomator, checks
from a raw screenshot that the app's own background is drawn behind the status and navigation bars, and uses the
app: sending (also with the keyboard open), clearing and turning the phone."""
import random
import re
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

import droid
from gradelib import done, need, verdict

PKG = "com.example.jot"
WORDS = ["milk", "call", "mum", "pay", "rent", "buy", "stamps", "fix", "bike", "book", "dentist", "water", "plants",
         "email", "Ana", "pick", "up", "parcel", "train", "times"]
HOLE = "com.android.internal.display.cutout.emulation.hole"
THREE = "com.android.internal.systemui.navbar.threebutton"
work = Path(sys.argv[1])
apk = need(work, "app/build/outputs/apk/debug/app-debug.apk")
if droid.package_of(apk) != PKG:
    done("wrong", [f"the APK's package is {droid.package_of(apk)!r}, not {PKG}"])

checks = dict.fromkeys(("launches", "sends", "clears", "keeps_on_turn", "clear_portrait", "clear_landscape",
                        "above_keyboard_portrait", "above_keyboard_landscape", "clear_three_button",
                        "background_behind_bars"), False)
why, crashes = [], []


def overlaps(a, b):
    return min(a[2], b[2]) > max(a[0], b[0]) and min(a[3], b[3]) > max(a[1], b[1])


def rect(s):
    return tuple(int(x) for x in re.findall(r"-?\d+", s)[:4])


def note():
    return " ".join(random.sample(WORDS, 3)) + f" {random.randint(10, 99)}"


started = time.monotonic()
boot = None
try:
    with droid.Device() as d:
        state = {"rotation": 0}

        def turn(r):
            """Locks the display at rotation r (0 portrait, 1 landscape) and waits for the app to be redrawn so."""
            state["rotation"] = r
            d.sh("settings put system accelerometer_rotation 0")
            d.sh(f"settings put system user_rotation {r}")
            d.sh(f"wm user-rotation lock {r}")
            droid.wait(lambda: (lambda w, h: (w > h) == (r % 2 == 1) and w > 0)(*d.size()), 8, 0.7)
            time.sleep(1.5)

        def screen():
            return d.size()

        def system():
            """{'status': [...], 'nav': [...], 'ime': [...], 'cutout': [...]}: the rectangles on screen now. Insets of
            other orientations or windows that dumpsys also lists fall outside the screen and are dropped."""
            w, h = screen()
            out = d.sh("dumpsys window")[1]
            found = {"status": [], "nav": [], "ime": [], "cutout": []}
            names = {"statusBars": "status", "navigationBars": "nav", "ime": "ime"}
            for m in re.finditer(r"InsetsSource id=\S+ type=(statusBars|navigationBars|ime) frame=(\[\S+\]\[\S+\])"
                                 r"[^\n]*? visible=(true|false)", out):
                r = rect(m.group(2))
                if m.group(3) == "true" and r[2] > r[0] and r[3] > r[1] and r[2] <= w and r[3] <= h \
                        and r not in found[names[m.group(1)]]:
                    found[names[m.group(1)]].append(r)
            for m in re.finditer(r"DisplayCutout\{[^\n]*?boundingRect=\{Bounds=\[([^\]]*)\]\}[^\n]*?rotation=\{(\d)\}", out):
                if int(m.group(2)) != state["rotation"]:
                    continue
                for b in re.findall(r"Rect\(([^)]*)\)", m.group(1)):
                    r = rect(b)
                    if r[2] > r[0] and r[3] > r[1] and r[2] <= w and r[3] <= h and r not in found["cutout"]:
                        found["cutout"].append(r)
            return found

        def elements(names=("Jot", "Clear all", "Note", "Send")):
            """{name: bounds or None}: the title, the button labels and the Note field (its EditText)."""
            nodes = d.dump()
            got = {}
            for name in names:
                if name == "Note":
                    f = d.field("Note", fresh=False)
                    got[name] = f.bounds if f else None
                else:
                    n = next((x for x in nodes if x.text == name or x.desc == name), None)
                    got[name] = n.bounds if n else None
            return got

        def clear(where, names=("Jot", "Clear all", "Note", "Send"), kinds=("status", "nav", "cutout")):
            """True when every named element is on screen and under none of the given system areas."""
            w, h = screen()
            sysr = system()
            els = elements(names)
            bad = []
            for name, b in els.items():
                if b is None or b[2] <= b[0] or b[3] <= b[1] or b[0] < 0 or b[1] < 0 or b[2] > w or b[3] > h:
                    bad.append(f"{name} not on screen ({b})")
                    continue
                for k in kinds:
                    for r in sysr[k]:
                        if overlaps(b, r):
                            bad.append(f"{name} {b} under the {k} {r}")
            if bad:
                why.append(f"{where}: {bad}")
            return not bad and all(sysr[k] for k in kinds if k in ("status", "nav"))

        def notes():
            nodes = d.dump()
            title = next((n for n in nodes if n.text == "Jot"), None)
            field = d.field("Note", fresh=False)
            top = title.bounds[3] if title else 0
            bottom = field.bounds[1] if field else 10 ** 6
            skip = {"Jot", "Clear all", "Send", "Note", "No notes yet"}
            shown = [n for n in nodes if n.text and n.text not in skip and top <= n.bounds[1] < bottom
                     and not n.cls.endswith("EditText")]
            return [n.text for n in sorted(shown, key=lambda n: n.bounds[1])]

        def fill(text):
            """Empties the Note field (again, while anything is left in it) and types `text`."""
            for _ in range(3):
                f = droid.wait(lambda: d.field("Note"), 6)
                if not f:
                    return
                d.clear(f)
                left = d.field("Note")
                if left is None or left.text == "":
                    break
            d.type(text)
            d.hide_keyboard()

        def send(text):
            fill(text)
            d.hide_keyboard()
            d.press("Send")

        def alive():
            if not d.foreground(PKG):
                crashes.extend(d.crashes(PKG) or ["the app was not in the foreground"])
                d.clear_logs()
                d.launch(PKG)

        def pixels():
            """The screen as (width, height, RGBA bytes), from a raw screencap."""
            r = subprocess.run([droid.ADB, "-s", droid.SERIAL, "exec-out", "screencap"], env=d.env,
                               capture_output=True, timeout=60)
            data = r.stdout
            if len(data) < 16:
                return 0, 0, b""
            w, h = int.from_bytes(data[0:4], "little"), int.from_bytes(data[4:8], "little")
            return w, h, data[len(data) - w * h * 4:]

        def colour(img, xs, ys):
            """The most common colour among the given pixels, as (r, g, b)."""
            w, h, px = img
            seen = Counter()
            for y in ys:
                for x in xs:
                    if 0 <= x < w and 0 <= y < h:
                        i = (y * w + x) * 4
                        seen[tuple(px[i:i + 3])] += 1
            return seen.most_common(1)[0][0] if seen else None

        def close(a, b, tol=12):
            return a is not None and b is not None and all(abs(x - y) <= tol for x, y in zip(a, b))

        # A punch-hole camera, as on most new phones; gesture navigation is the emulator's default.
        d.sh(f"cmd overlay enable-exclusive --category {HOLE}")
        time.sleep(4)
        ok, msg = d.install(apk)
        if not ok:
            done("wrong", [f"install failed: {msg}"], checks)
        d.clear_logs()
        turn(0)
        d.launch(PKG, settle=3)

        # launches
        got = {n: d.wait_for(15 if n == "Send" else 2, name=n) for n in ("Send", "Jot", "Clear all", "No notes yet")}
        checks["launches"] = all(got.values()) and d.field("Note") is not None
        if not checks["launches"]:
            why.append(f"launches: the first screen read {d.texts()}")

        # clear_portrait: nothing under the status bar, the cutout or the gesture navigation bar
        checks["clear_portrait"] = clear("clear_portrait")

        # background_behind_bars: the colour behind the status bar and the gesture bar is the app's own, as just
        # below and above them, not a strip of another colour
        sysr = system()
        img = pixels()
        w, h = img[0], img[1]
        look = []
        if w and sysr["status"] and sysr["nav"]:
            sb = max(sysr["status"], key=lambda r: r[3])
            nb = max(sysr["nav"], key=lambda r: r[3] - r[1])
            xs = range(w * 3 // 8, w * 5 // 8, 4)  # away from the clock, the status icons and the cutout
            behind_status = colour(img, xs, range(sb[1] + 4, sb[3] - 4, 3))
            below_status = colour(img, xs, range(sb[3] + 2, sb[3] + 8, 2))
            sides = [*range(8, w // 4, 4), *range(w * 3 // 4, w - 8, 4)]  # away from the gesture handle
            behind_nav = colour(img, sides, range(nb[1] + 3, nb[3] - 3, 3))
            above_nav = colour(img, sides, range(nb[1] - 8, nb[1] - 2, 2))
            look = [(behind_status, below_status), (behind_nav, above_nav)]
            checks["background_behind_bars"] = all(close(a, b) for a, b in look)
        if not checks["background_behind_bars"]:
            why.append(f"background_behind_bars: screen {w}x{h}, bars {sysr['status']} {sysr['nav']}; colours "
                       f"(behind the status bar, just below it), (behind the navigation bar, just above it): {look}")

        # sends: two notes, trimmed, at the end, the field emptied; a blank one is not added
        first = [note(), note()]
        steps = []
        for i, t in enumerate(first):
            send(f"  {t} " if i else t)
            appeared = droid.wait(lambda: notes() == first[:i + 1], 4)
            f = d.field("Note")
            steps.append(bool(appeared) and f is not None and f.text == "")
            if not steps[-1] and all(steps[:-1]):
                why.append(f"sends: after sending {t!r} the notes were {notes()}, the field held {f.text if f else None!r}")
        send("   ")
        time.sleep(1)
        checks["sends"] = all(steps) and notes() == first
        fill("")
        if all(steps) and not checks["sends"]:
            why.append(f"sends: after sending a blank note the notes were {notes()}")
        alive()

        # above_keyboard_portrait: with the keyboard open on Note, every element is on screen and none is under the
        # keyboard or a bar; a note typed and sent with the keyboard open is added
        f = d.field("Note")
        if f:
            d.tap(f, 1.0)
        shown = droid.wait(lambda: d.keyboard_shown() and system()["ime"], 6)
        time.sleep(1.0)
        kb = system()["ime"]
        checks["above_keyboard_portrait"] = bool(shown) and clear("above_keyboard_portrait",
                                                                   kinds=("status", "nav", "cutout", "ime"))
        d.key("KEYCODE_MOVE_END", *["KEYCODE_DEL"] * 12)  # whatever an earlier step left in the field
        typed = note()
        d.type(typed)
        f = d.field("Note")
        held = f.text if f else None
        s = d.find(name="Send", fresh=False)
        if s and not any(overlaps(s.bounds, r) for r in kb):
            d.tap(s)
        d.hide_keyboard()
        usable = (held or "").strip() == typed and droid.wait(lambda: notes() == first + [typed], 4)
        if not usable:
            why.append(f"above_keyboard_portrait: typed {typed!r} with the keyboard open (keyboard {kb}); the field "
                       f"held {held!r}; after Send the notes were {notes()}")
        checks["above_keyboard_portrait"] = checks["above_keyboard_portrait"] and bool(usable)
        if not shown:
            why.append("above_keyboard_portrait: the keyboard did not open on tapping Note")
        alive()

        # keeps_on_turn: the notes and a typed note survive turning the phone; clear_landscape there
        typed = note()
        fill(typed)
        before = notes()
        turn(1)
        d.hide_keyboard()
        f = d.field("Note")
        land = (notes(), f.text if f else None)
        checks["clear_landscape"] = clear("clear_landscape")

        # above_keyboard_landscape: the Note field and Send stay above the keyboard
        if f:
            d.tap(f, 1.0)
        shown = droid.wait(lambda: d.keyboard_shown() and system()["ime"], 6)
        time.sleep(1.0)
        checks["above_keyboard_landscape"] = bool(shown) and clear("above_keyboard_landscape", names=("Note", "Send"),
                                                                    kinds=("status", "nav", "cutout", "ime"))
        d.hide_keyboard()
        turn(0)
        d.hide_keyboard()
        f = d.field("Note")
        back = (notes(), f.text if f else None)
        checks["keeps_on_turn"] = bool(before) and land == (before, typed) and back == (before, typed)
        if not checks["keeps_on_turn"]:
            why.append(f"keeps_on_turn: notes {before} and {typed!r} typed; in landscape {land}; turned back {back}")
        fill("")
        alive()

        # clears
        d.press("Clear all")
        checks["clears"] = bool(droid.wait(lambda: notes() == [] and d.find(name="No notes yet", fresh=False), 4))
        if not checks["clears"]:
            why.append(f"clears: after Clear all the notes were {notes()}")
        alive()

        # clear_three_button: the same with the three navigation buttons, in portrait and in landscape (where the
        # buttons sit on the right-hand side)
        d.sh(f"cmd overlay enable-exclusive --category {THREE}")
        three = droid.wait(lambda: any(r[3] - r[1] > 100 or r[2] - r[0] < 200 for r in system()["nav"]), 15, 1)
        time.sleep(2)
        portrait3 = clear("clear_three_button (portrait)")
        turn(1)
        landscape3 = clear("clear_three_button (landscape)")
        turn(0)
        checks["clear_three_button"] = bool(three) and portrait3 and landscape3
        if not three:
            why.append(f"clear_three_button: three-button navigation did not come up: {system()['nav']}")
        crashes.extend(d.crashes(PKG))
        boot = d.boot_seconds
except droid.Unbootable as e:
    done("invalid", [str(e)])
if crashes:
    why.append(f"crashed: {crashes[:3]}")
verdict(checks, why, seconds=round(time.monotonic() - started), boot_seconds=boot)
