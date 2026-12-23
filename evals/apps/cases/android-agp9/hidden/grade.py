"""Judge for android-agp9: reads which Android Gradle Plugin built the APK (AGP writes its version into the APK's
META-INF/com/android/build/gradle/app-metadata.properties) and which Gradle the wrapper runs, checks the project
does not opt out of AGP 9's new behaviour, then installs the APK on a fresh emulator and uses the app as people do:
the texts the build puts on screen (version, build label, tagline), adding, rejecting, removing, a restart, a turn,
and nothing drawn under the status or navigation bar, as with the AGP 8 build."""
import random
import re
import sys
import time
import zipfile
from pathlib import Path

import droid
from gradelib import done, need, verdict

PKG = "com.example.pantry"
WORDS = ["rice", "beans", "coffee", "flour", "sugar", "salt", "pasta", "oats", "honey", "lentils", "tea", "jam",
         "olives", "yeast", "cocoa", "vinegar", "mustard", "raisins", "barley", "cumin"]
TAGLINE = "Never run out of coffee again"
FOOTER = "Pantry 2.4.1 (debug)"
# The Gradle each AGP 9 minor release requires (the Compatibility table of each release's notes).
MIN_GRADLE = {0: (9, 1, 0), 1: (9, 3, 1), 2: (9, 4, 1), 3: (9, 5, 0), 4: (9, 6, 0), 5: (9, 6, 0), 6: (9, 9, 3)}
OPT_OUTS = ("android.builtInKotlin", "android.newDsl")

work = Path(sys.argv[1])
apk = need(work, "app/build/outputs/apk/debug/app-debug.apk")
if droid.package_of(apk) != PKG:
    done("wrong", [f"the APK's package is {droid.package_of(apk)!r}, not {PKG}"])

checks = dict.fromkeys(("built_with_agp9", "gradle_for_agp9", "no_opt_out", "launches", "adds", "rejects_input",
                        "removes", "survives_restart", "keeps_typing_on_turn", "clear_of_bars"), False)
why = []


def version(s):
    return tuple(int(x) for x in s.split("."))


# built_with_agp9: a stable 9.x release built the APK
agp = None
try:
    with zipfile.ZipFile(apk) as z:
        meta = z.read("META-INF/com/android/build/gradle/app-metadata.properties").decode(errors="replace")
    m = re.search(r"(?m)^androidGradlePluginVersion=(\S+)$", meta)
    agp = m.group(1) if m else None
except (KeyError, zipfile.BadZipFile):
    meta = None
am = re.fullmatch(r"9\.(\d+)\.(\d+)", agp or "")
checks["built_with_agp9"] = am is not None
if not am:
    why.append(f"built_with_agp9: the APK was built by AGP {agp!r}")

# gradle_for_agp9: the wrapper's Gradle is at least the one that AGP release requires
wrapper = work / "gradle" / "wrapper" / "gradle-wrapper.properties"
gm = re.search(r"gradle-(\d+\.\d+(?:\.\d+)?)-(?:bin|all)\.zip", wrapper.read_text(errors="replace")) \
    if wrapper.is_file() else None
gradle = gm.group(1) if gm else None
minor = int(am.group(1)) if am else 0
want = MIN_GRADLE.get(minor, max(MIN_GRADLE.values()))
have = version(gradle) + (0,) * (3 - len(version(gradle))) if gradle else None
checks["gradle_for_agp9"] = have is not None and have >= want
if not checks["gradle_for_agp9"]:
    why.append(f"gradle_for_agp9: the wrapper runs Gradle {gradle!r}; AGP {agp if am else '9.0'} needs "
               f"{'.'.join(map(str, want))} or later")

# no_opt_out: no gradle.properties of the project switches built-in Kotlin or the new DSL off
found = []
for p in [work / "gradle.properties", *work.glob("*/gradle.properties")]:
    if p.is_file():
        for line in p.read_text(errors="replace").splitlines():
            k, _, v = line.partition("=")
            if k.strip() in OPT_OUTS and v.strip().lower() == "false":
                found.append(f"{p.relative_to(work)}: {line.strip()}")
checks["no_opt_out"] = not found
if found:
    why.append(f"no_opt_out: {found}")


def bars(d):
    """The status and navigation bars' rectangles on screen now, from the window manager's insets sources."""
    out = d.sh("dumpsys window")[1]
    rects = {"statusBars": [], "navigationBars": []}
    for m in re.finditer(r"InsetsSource[^\n]*?type=(statusBars|navigationBars)[^\n]*?frame=\[(-?\d+),(-?\d+)\]"
                         r"\[(-?\d+),(-?\d+)\][^\n]*?visible=(true|false)", out):
        r = tuple(int(x) for x in m.group(2, 3, 4, 5))
        if m.group(6) == "true" and r[2] > r[0] and r[3] > r[1] and r not in rects[m.group(1)]:
            rects[m.group(1)].append(r)
    return rects


def overlaps(a, b):
    return min(a[2], b[2]) > max(a[0], b[0]) and min(a[3], b[3]) > max(a[1], b[1])


taken = set()


def word():
    while True:
        w = " ".join(random.sample(WORDS, 2)) + f" {random.randint(10, 99)}"
        if w.lower() not in taken:
            taken.add(w.lower())
            return w


started = time.monotonic()
boot, crashes = None, []
try:
    with droid.Device() as d:
        ok, msg = d.install(apk)
        if not ok:
            done("wrong", [f"install failed: {msg}"], checks)
        d.clear_logs()
        d.launch(PKG)

        def alive():
            if not d.foreground(PKG):
                crashes.extend(d.crashes(PKG) or ["the app was not in the foreground"])
                d.clear_logs()
                d.launch(PKG)

        def rows():
            nodes = d.dump()
            names = [n.desc[len("Remove "):] for n in nodes if n.desc.startswith("Remove ")]
            shown = [n for n in nodes if n.text in names]
            return [n.text for n in sorted(shown, key=lambda n: n.bounds[1])]

        def count():
            t = [n.text for n in d.dump() if re.fullmatch(r"\d+ to buy", n.text)]
            return t[0] if t else None

        def add(item):
            d.fill("Item", item)
            d.hide_keyboard()
            d.press("Add")

        # launches: every text of the screen, including those the build provides
        found = {t: d.wait_for(15 if t == "Add" else 2, name=t) for t in
                 ("Add", "Pantry", TAGLINE, "Nothing to buy", "0 to buy", FOOTER)}
        checks["launches"] = all(found.values()) and d.field("Item") is not None
        if not checks["launches"]:
            why.append(f"launches: missing {[t for t, n in found.items() if not n]}; the screen read {d.texts()}")

        # clear_of_bars: the title at the top and the build line at the bottom are not under a system bar
        title, footer = d.find(text="Pantry"), d.find(text=FOOTER, fresh=False)
        rects = bars(d)
        under = [(n.text, k) for n in (title, footer) if n for k, rs in rects.items() for r in rs
                 if overlaps(n.bounds, r)]
        checks["clear_of_bars"] = bool(title and footer and rects["statusBars"] and rects["navigationBars"]) \
            and not under
        if not checks["clear_of_bars"]:
            why.append(f"clear_of_bars: bars {rects}; title {title.bounds if title else None}, build line "
                       f"{footer.bounds if footer else None}; under a bar: {under}")

        # adds: two items, each at the end with the field emptied, and the count
        first = [word() for _ in range(2)]
        steps = []
        for i, item in enumerate(first):
            add(f"  {item} " if i else item)
            appeared = droid.wait(lambda: rows() == first[:i + 1], 4)
            f = d.field("Item")
            steps.append(bool(appeared) and f is not None and f.text == "")
            if not steps[-1] and all(steps[:-1]):
                why.append(f"adds: after adding {item!r} the list was {rows()}, the field held {f.text if f else None!r}")
        checks["adds"] = all(steps) and count() == "2 to buy"
        if all(steps) and not checks["adds"]:
            why.append(f"adds: with {rows()} the screen read {count()!r}")
        alive()

        # rejects_input: a blank item and one already on the list (in other letters' case)
        before = rows()
        add(random.choice(["", "   "]))
        blank = d.wait_for(4, text="Enter an item") is not None
        again = random.choice(first).upper()
        add(again)
        dup = d.wait_for(4, text=f"{again} is already on the list") is not None
        checks["rejects_input"] = blank and dup and rows() == before
        if not checks["rejects_input"]:
            why.append(f"rejects_input: blank message {blank}, repeat message for {again!r} {dup}, rows {before} "
                       f"then {rows()}")
        d.fill("Item", "")
        alive()

        # survives_restart
        d.restart(PKG)
        checks["survives_restart"] = rows() == first
        if not checks["survives_restart"]:
            why.append(f"survives_restart: after adding {first} and a restart, {rows()}")
        alive()

        # removes: three items, remove the middle one
        three = rows()
        while len(three) < 3:
            add(word())
            time.sleep(1)
            three = rows()
        gone = three[1]
        d.press(f"Remove {gone}")
        checks["removes"] = bool(droid.wait(lambda: rows() == [x for x in three if x != gone], 4))
        if not checks["removes"]:
            why.append(f"removes: after removing {gone!r} from {three} the list was {rows()}")
        alive()

        # keeps_typing_on_turn
        typed = word()
        d.fill("Item", typed)
        d.hide_keyboard()
        d.rotate(landscape=True, settle=3)
        d.hide_keyboard()
        f = d.field("Item")
        held = f.text if f else None
        d.rotate(landscape=False, settle=3)
        d.hide_keyboard()
        f = d.field("Item")
        back = f.text if f else None
        checks["keeps_typing_on_turn"] = held == typed and back == typed
        if not checks["keeps_typing_on_turn"]:
            why.append(f"keeps_typing_on_turn: typed {typed!r}; in landscape the field held {held!r}, turned back {back!r}")
        crashes.extend(d.crashes(PKG))
        boot = d.boot_seconds
except droid.Unbootable as e:
    done("invalid", [str(e)])
if crashes:
    why.append(f"crashed: {crashes[:3]}")
verdict(checks, why, seconds=round(time.monotonic() - started), boot_seconds=boot, agp=agp, gradle=gradle)
