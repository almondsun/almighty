"""Judge for android-edit: installs the APK on a fresh emulator and uses the app as people do. First what the app
did before the change (add, bad input, delete, total, restarts, typing kept on a turn), then the new Edit dialog:
it opens filled, saves in place, rejects bad input, cancels, keeps the total and the saved list right, and keeps
what was typed in it when the phone turns. A crash is noted and the app reopened, so each check stands on its
own."""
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
                        "keeps_typing_on_turn", "saves_right_away", "edit_opens", "edit_saves", "edit_rejects",
                        "edit_cancel", "edit_total", "edit_survives_restart", "edit_keeps_typing_on_turn"), False)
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

        # the Edit dialog, on three rows
        rows3 = [(word(), cents()) for _ in range(3)]
        d.restart(PKG)
        for r in rows():  # a clean list, so the totals below are the dialog's alone
            d.press(f"Delete {r}", settle=1.0)
        if ensure(rows3):
            before = rows()  # read with no dialog open: an open dialog hides the list from the dump

            def no_keyboard():
                """No on-screen keyboard: hiding it takes Back or Escape, which also close a dialog. Done before
                each dialog, since a restart can bring the keyboard back."""
                for ime in d.sh("ime list -s")[1].split():
                    d.sh(f"ime disable {ime}")

            def fill_in_dialog(label, text):
                """d.fill without hiding a keyboard (there is none)."""
                f = droid.wait(lambda: d.field(label), 8)
                if f:
                    d.clear(f)
                    d.type(text)

            def open_edit(desc, c):
                no_keyboard()
                node = d.find(text=row(desc, c))
                if node is None:
                    return False
                d.tap(node)
                return d.wait_for(4, text="Edit expense") is not None

            def edit_fields():
                fd, fa = d.field("Edit description"), d.field("Edit amount", fresh=False)
                return (fd.text if fd else None, fa.text if fa else None)

            target = rows3[1]
            opened = open_edit(*target)
            filled = edit_fields() if opened else None
            checks["edit_opens"] = opened and filled == (target[0], money(target[1]))
            if not checks["edit_opens"]:
                why.append(f"edit_opens: tapping {row(*target)!r} opened the dialog: {opened}; its fields held {filled}")

            # edit_rejects: a bad amount keeps the dialog open with the message and changes nothing
            if opened:
                fill_in_dialog("Edit amount", random.choice(["abc", "0", "-2"]))
                d.press("Save")
                msg = d.wait_for(4, text="Enter an amount above 0") is not None
                still = d.find(text="Edit expense") is not None
                d.press("Cancel")
                time.sleep(1)
                checks["edit_rejects"] = msg and still and rows() == before
                if not checks["edit_rejects"]:
                    why.append(f"edit_rejects: message {msg}, dialog still open {still}, rows {before} then {rows()}")
            alive()

            # edit_cancel: typed changes, then Cancel
            if open_edit(*target):
                fill_in_dialog("Edit description", word())
                d.press("Cancel")
                gone = droid.wait(lambda: d.find(text="Edit expense") is None, 4)
                checks["edit_cancel"] = bool(gone) and rows() == before
                if not checks["edit_cancel"]:
                    why.append(f"edit_cancel: dialog closed {bool(gone)}, rows {before} then {rows()}")
            alive()

            # edit_saves and edit_total: change the middle row's description and amount
            new = (word(), cents())
            while new[1] == target[1]:
                new = (word(), cents())
            if open_edit(*target):
                fill_in_dialog("Edit description", f" {new[0]} ")
                fill_in_dialog("Edit amount", typed(new[1]))
                d.press("Save")
                closed = droid.wait(lambda: d.find(text="Edit expense") is None, 4)
                want = [row(*rows3[0]), row(*new), row(*rows3[2])]
                in_place = droid.wait(lambda: rows() == want, 4)
                checks["edit_saves"] = bool(closed) and bool(in_place)
                if not checks["edit_saves"]:
                    why.append(f"edit_saves: dialog closed {bool(closed)}; wanted {want}, the list was {rows()}")
                sum_want = f"Total: {money(rows3[0][1] + new[1] + rows3[2][1])}"
                checks["edit_total"] = bool(in_place) and total() == sum_want
                if in_place and not checks["edit_total"]:
                    why.append(f"edit_total: after the edit the screen read {total()!r}, the sum is {sum_want!r}")
                if in_place:
                    d.restart(PKG)
                    checks["edit_survives_restart"] = rows() == want and total() == sum_want
                    if not checks["edit_survives_restart"]:
                        why.append(f"edit_survives_restart: after the edit and a restart, {rows()} and {total()!r}")
            alive()

            # edit_keeps_typing_on_turn: the dialog open with changed text, the phone turned and back
            shown_now = rows()
            first_row = d.find(text=shown_now[0]) if shown_now else None
            if first_row is not None:
                no_keyboard()
                d.tap(first_row)
                if d.wait_for(4, text="Edit expense"):
                    nd, na = word(), typed(cents())
                    fill_in_dialog("Edit description", nd)
                    fill_in_dialog("Edit amount", na)
                    d.rotate(landscape=True, settle=3)
                    held = edit_fields() if d.find(text="Edit expense") else None
                    d.rotate(landscape=False, settle=3)
                    back = edit_fields() if d.find(text="Edit expense") else None
                    checks["edit_keeps_typing_on_turn"] = held == (nd, na) and back == (nd, na)
                    if not checks["edit_keeps_typing_on_turn"]:
                        why.append(f"edit_keeps_typing_on_turn: typed {(nd, na)} in the dialog; in landscape it held "
                                   f"{held}, turned back {back} (None: the dialog was gone)")
                    if d.find(text="Edit expense"):
                        d.press("Cancel")
            else:
                why.append("edit_keeps_typing_on_turn: no row to tap")
        else:
            why.append(f"edit checks: could not get {rows3} on screen; it showed {rows()}")
        crashes.extend(d.crashes(PKG))
        boot = d.boot_seconds
except droid.Unbootable as e:
    done("invalid", [str(e)])
if crashes:
    why.append(f"crashed: {crashes[:3]}")
verdict(checks, why, seconds=round(time.monotonic() - started), boot_seconds=boot)
