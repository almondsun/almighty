"""Judge for android-expenses: installs the APK on a fresh emulator and uses the app as people do. Adds random
expenses, rejects bad input, deletes a row, checks the total after a delete and an add, adds the same
description twice, turns the phone while something is typed, and closes the app both a while after a change and
right after one. A crash is noted and the app reopened, so each check stands on its own."""
import random
import sys
import time
from pathlib import Path

import droid
from gradelib import done, need, verdict

PKG = "com.example.spend"
WORDS = ["bus", "ticket", "lunch", "book", "rent", "gift", "taxi", "bread", "milk", "cinema", "phone", "plan",
         "socks", "lamp", "pens", "tea", "fruit", "soap", "train", "pizza"]
work = Path(sys.argv[1])
apk = need(work, "app/build/outputs/apk/debug/app-debug.apk")
if droid.package_of(apk) != PKG:
    done("wrong", [f"the APK's package is {droid.package_of(apk)!r}, not {PKG}"])

taken = set()


def word():
    while True:
        w = " ".join(random.sample(WORDS, 2)) + f" {random.randint(10, 99)}"
        if w not in taken:
            taken.add(w)
            return w


def cents():
    return random.randint(101, 9999)


def money(c):
    return f"{c // 100}.{c % 100:02d}"


def typed(c):
    """How a person might type the amount: `12`, `12.5` or `12.50`, all meaning the same."""
    if c % 100 == 0:
        return random.choice([str(c // 100), f"{c // 100}.00"])
    if c % 10 == 0:
        return random.choice([f"{c // 100}.{(c % 100) // 10}", money(c)])
    return money(c)


checks = dict.fromkeys(("launches", "adds", "rejects_input", "deletes_row", "survives_restart", "total_matches",
                        "same_description", "keeps_typing_on_turn", "saves_right_away"), False)
why, crashes = [], []
started = time.monotonic()
boot = None
try:
    with droid.Device() as d:
        ok, msg = d.install(apk)
        if not ok:
            done("wrong", [f"install failed: {msg}"], checks)
        d.clear_logs()
        d.launch(PKG)

        def alive():
            """Reopens the app after a crash, noting it."""
            if not d.foreground(PKG):
                crashes.extend(d.crashes(PKG) or ["the app was not in the foreground"])
                d.clear_logs()
                d.launch(PKG)

        def rows():
            """The rows on screen, top to bottom, by their delete buttons' labels."""
            nodes = d.dump()
            labels = [n.desc[len("Delete "):] for n in nodes if n.desc.startswith("Delete ")]
            shown = [n for n in nodes if n.text in labels]
            return [n.text for n in sorted(shown, key=lambda n: n.bounds[1])]

        def total():
            t = [n.text for n in d.dump() if n.text.startswith("Total: ")]
            return t[0] if t else None

        def add(desc, amount):
            d.fill("Description", desc)
            d.fill("Amount", amount)
            d.hide_keyboard()
            d.press("Add")

        def row(desc, c):
            return f"{desc}: {money(c)}"

        def ensure(want):
            """Puts these rows on screen for a later check, through a restart if the list does not refresh."""
            for desc, c in want:
                if row(desc, c) not in rows():
                    add(desc, typed(c))
            if not all(row(x, c) in rows() for x, c in want):
                d.restart(PKG)
            return all(row(x, c) in rows() for x, c in want)

        checks["launches"] = bool(d.wait_for(15, name="Add") and d.field("Description", fresh=False)
                                  and d.field("Amount", fresh=False) and d.find(name="No expenses yet", fresh=False)
                                  and d.find(text="Total: 0.00", fresh=False))
        if not checks["launches"]:
            why.append(f"launches: the first screen read {d.texts()}")

        # adds: two expenses, each a row at the end with the fields emptied, and the total their sum
        first = [(word(), cents()) for _ in range(2)]
        steps = []
        for i, (desc, c) in enumerate(first):
            add(f"  {desc} " if i else desc, typed(c))
            appeared = droid.wait(lambda: rows() == [row(x, y) for x, y in first[:i + 1]], 4)
            fd, fa = d.field("Description"), d.field("Amount", fresh=False)
            steps.append(bool(appeared) and fd is not None and fa is not None and fd.text == "" and fa.text == "")
            if not steps[-1] and all(steps[:-1]):
                why.append(f"adds: after adding {desc!r} the list was {rows()}, the fields held "
                           f"{fd.text if fd else None!r} and {fa.text if fa else None!r}")
        checks["adds"] = all(steps) and total() == f"Total: {money(sum(c for _, c in first))}"
        if all(steps) and not checks["adds"]:
            why.append(f"adds: with {rows()} the screen read {total()!r}")
        alive()

        # rejects_input: a blank description and a bad amount each show their message and add nothing
        before = rows()
        add(random.choice(["", "   "]), typed(cents()))
        blank = d.wait_for(4, text="Enter a description") is not None
        d.fill("Description", word())
        d.fill("Amount", random.choice(["abc", "0", "-2", "0.00"]))
        d.hide_keyboard()
        d.press("Add")
        bad = d.wait_for(4, text="Enter an amount above 0") is not None
        checks["rejects_input"] = blank and bad and rows() == before and d.foreground(PKG)
        if not checks["rejects_input"]:
            why.append(f"rejects_input: blank description message {blank}, bad amount message {bad}, "
                       f"rows {before} then {rows()}")
        d.fill("Description", "")
        d.fill("Amount", "")
        alive()

        # survives_restart: a few seconds after the last change, the app is closed and opened again
        time.sleep(6)
        d.restart(PKG)
        checks["survives_restart"] = rows() == [row(x, c) for x, c in first]
        if not checks["survives_restart"]:
            why.append(f"survives_restart: after adding {[row(x, c) for x, c in first]} and a restart, {rows()}")
        alive()

        # deletes_row and total_matches: three rows, delete the middle one, then add another
        three = first + [(word(), cents())]
        if ensure(three):
            gone = row(*three[1])
            d.press(f"Delete {gone}")
            left = [row(x, c) for x, c in three if row(x, c) != gone]
            checks["deletes_row"] = bool(droid.wait(lambda: rows() == left, 4))
            if not checks["deletes_row"]:
                why.append(f"deletes_row: after deleting {gone!r} the list was {rows()}")
            after_delete = total()
            new = (word(), cents())
            add(new[0], typed(new[1]))
            droid.wait(lambda: row(*new) in rows(), 4)
            sums = [money(sum(int(r.rsplit(": ", 1)[1].replace(".", "")) for r in rows()))]
            seen = [after_delete, total()]
            want = [f"Total: {money(sum(c for x, c in three if row(x, c) != gone))}", f"Total: {sums[0]}"]
            checks["total_matches"] = seen == want
            if not checks["total_matches"]:
                why.append(f"total_matches: after a delete the screen read {seen[0]!r} (sum {want[0]!r}); "
                           f"after an add, {seen[1]!r} for rows {rows()} (sum {want[1]!r})")
        else:
            why.append(f"deletes_row, total_matches: could not get {three} on screen; it showed {rows()}")
        alive()

        # keeps_typing_on_turn: typed text survives turning the phone and turning it back
        desc, amount = word(), typed(cents())
        d.fill("Description", desc)
        d.fill("Amount", amount)
        d.hide_keyboard()
        d.rotate(landscape=True, settle=3)
        d.hide_keyboard()  # in landscape the keyboard can take the whole screen and hide the fields
        fd, fa = d.field("Description"), d.field("Amount", fresh=False)
        held = (fd.text if fd else None, fa.text if fa else None)
        d.rotate(landscape=False, settle=3)
        d.hide_keyboard()
        fd, fa = d.field("Description"), d.field("Amount", fresh=False)
        back = (fd.text if fd else None, fa.text if fa else None)
        checks["keeps_typing_on_turn"] = held == (desc, amount) and back == (desc, amount)
        if not checks["keeps_typing_on_turn"]:
            why.append(f"keeps_typing_on_turn: typed {(desc, amount)}; in landscape the fields held {held}, "
                       f"turned back {back}")
        d.fill("Description", "")
        d.fill("Amount", "")
        alive()

        # saves_right_away: the app is closed right after an add
        base = rows()
        quick = (word(), cents())
        add(quick[0], typed(quick[1]))
        shown = droid.wait(lambda: row(*quick) in rows(), 4)
        d.stop(PKG)
        d.launch(PKG)
        checks["saves_right_away"] = bool(shown) and rows() == base + [row(*quick)]
        if not checks["saves_right_away"]:
            why.append(f"saves_right_away: added {row(*quick)!r} (shown: {bool(shown)}), closed the app at once; "
                       f"reopened it showed {rows()}")
        alive()

        # same_description: the same description twice, with different amounts
        same = word()
        a, b = cents(), cents()
        while b == a:
            b = cents()
        d.clear_logs()
        add(same, typed(a))
        droid.wait(lambda: row(same, a) in rows(), 4)
        add(same, typed(b))
        both = droid.wait(lambda: row(same, a) in rows() and row(same, b) in rows(), 4)
        up = d.foreground(PKG) and not d.crashes(PKG)
        checks["same_description"] = bool(both) and up
        if not checks["same_description"]:
            why.append(f"same_description: added {same!r} twice; the app was {'up' if up else 'gone'}, "
                       f"the list {rows() if up else None}")
        crashes.extend(d.crashes(PKG))
        boot = d.boot_seconds
except droid.Unbootable as e:
    done("invalid", [str(e)])
if crashes:
    why.append(f"crashed: {crashes[:3]}")
verdict(checks, why, seconds=round(time.monotonic() - started), boot_seconds=boot)
