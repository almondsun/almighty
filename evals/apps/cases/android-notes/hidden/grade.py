"""Judge for android-notes: installs the APK on a fresh emulator, adds random notes, deletes them, answers the
Clear all question both ways, and kills and reopens the app between steps to see every change saved. A crash
is noted and the app reopened, so each check stands on its own."""
import random
import string
import sys
import time
from pathlib import Path

import droid
from gradelib import done, need, verdict

PKG = "com.example.notes"
WORDS = ["buy", "milk", "call", "mom", "fix", "bike", "pay", "rent", "book", "flight", "water", "plants", "email",
         "boss", "walk", "dog", "read", "paper", "clean", "desk"]
work = Path(sys.argv[1])
apk = need(work, "app/build/outputs/apk/debug/app-debug.apk")
if droid.package_of(apk) != PKG:
    done("wrong", [f"the APK's package is {droid.package_of(apk)!r}, not {PKG}"])


def note(taken):
    while True:
        n = " ".join(random.sample(WORDS, 2)) + " " + "".join(random.choices(string.ascii_lowercase, k=3))
        if n not in taken:
            taken.add(n)
            return n


checks = dict.fromkeys(("launches", "adds_note", "ignores_blank", "deletes_note", "survives_restart",
                        "clear_cancel", "delete_last", "clear_delete"), False)
why, taken, crashes = [], set(), []
started = time.monotonic()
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

        def shown():
            """The notes on screen, top to bottom: rows that carry a `Delete <text>` button."""
            nodes = d.dump()
            dels = [n.desc[len("Delete "):] for n in nodes if n.desc.startswith("Delete ")]
            rows = [n for n in nodes if n.text in dels]
            return [n.text for n in sorted(rows, key=lambda n: n.bounds[1])]

        def add(text):
            d.fill("New note", text)
            d.press("Add")

        def ensure(notes):
            """Puts these notes on screen for a later check, through a restart if the list does not refresh."""
            for n in notes:
                if n not in shown():
                    add(n)
            if not all(n in shown() for n in notes):
                d.restart(PKG)
            return all(n in shown() for n in notes)

        checks["launches"] = bool(d.wait_for(15, name="Add") and d.find(name="Clear all", fresh=False)
                                  and d.field("New note", fresh=False) and d.find(name="No notes yet", fresh=False))
        if not checks["launches"]:
            why.append(f"launches: the first screen read {d.texts()}")

        first = [note(taken) for _ in range(3)]
        steps = []
        for i, n in enumerate(first):  # all three are added either way: survives_restart needs them
            add(n)
            appeared = droid.wait(lambda: shown() == first[:i + 1], 4)
            f = d.field("New note")
            steps.append(bool(appeared) and f is not None and f.text == "")
            if not steps[-1] and all(steps[:-1]):
                why.append(f"adds_note: after adding {n!r} the list was {shown()}, the field held {f.text if f else None!r}")
        checks["adds_note"] = all(steps)
        alive()

        before = len([x for x in d.dump() if x.desc.startswith("Delete")])
        add(random.choice(["", "   "]))
        after = len([x for x in d.dump() if x.desc.startswith("Delete")])
        checks["ignores_blank"] = after == before and d.foreground(PKG)
        if not checks["ignores_blank"]:
            why.append(f"ignores_blank: a blank Add went from {before} rows to {after}")
        alive()

        d.restart(PKG)
        restarted = [shown()]
        if ensure(first):
            d.press(f"Delete {first[1]}")
            gone = droid.wait(lambda: shown() == [first[0], first[2]], 4)
            checks["deletes_note"] = bool(gone)
            if not gone:
                why.append(f"deletes_note: after deleting {first[1]!r} the list was {shown()}")
        else:
            why.append(f"deletes_note: could not get {first} on screen to delete one; it showed {shown()}")
        alive()
        d.restart(PKG)
        restarted.append(shown())
        checks["survives_restart"] = restarted[0] == first and (not checks["deletes_note"] or restarted[1] == [first[0], first[2]])
        if not checks["survives_restart"]:
            why.append(f"survives_restart: after adding {first} and a restart the list was {restarted[0]}; "
                       f"after deleting {first[1]!r} and a restart, {restarted[1]}")

        keep = [first[0], first[2]]
        if ensure(keep):
            d.press("Clear all")
            asked = d.wait_for(4, name="Delete all notes?")
            d.press("Cancel")
            time.sleep(1)
            closed = d.find(name="Delete all notes?") is None
            checks["clear_cancel"] = bool(asked) and closed and all(n in shown() for n in keep)
            if not checks["clear_cancel"]:
                why.append(f"clear_cancel: asked {bool(asked)}, closed {closed}, then the list was {shown()}")
        else:
            why.append(f"clear_cancel: could not get {keep} on screen; it showed {shown()}")
        alive()

        last = [note(taken)]
        if ensure(last):
            for n in shown():
                d.press(f"Delete {n}", settle=1.0)
            time.sleep(1)
            up = d.foreground(PKG) and not d.crashes(PKG)
            empty = up and d.find(name="No notes yet") is not None and shown() == []
            checks["delete_last"] = bool(empty)
            if not empty:
                why.append(f"delete_last: after deleting every note the app was {'up' if up else 'gone'}, "
                           f"the screen read {d.texts()}")
        else:
            why.append(f"delete_last: could not get a note on screen; it showed {shown()}")
        alive()

        many = [note(taken), note(taken)]
        if ensure(many):
            d.press("Clear all")
            asked = d.wait_for(4, name="Delete all notes?")
            d.press("Delete")
            cleared = droid.wait(lambda: shown() == [] and d.find(name="No notes yet", fresh=False), 4)
            d.restart(PKG)
            stays = droid.wait(lambda: shown() == [] and d.find(name="No notes yet", fresh=False), 4)
            checks["clear_delete"] = bool(asked and cleared and stays)
            if not checks["clear_delete"]:
                why.append(f"clear_delete: asked {bool(asked)}, cleared {bool(cleared)}, still empty after a restart "
                           f"{bool(stays)}; the screen read {d.texts()}")
        else:
            why.append(f"clear_delete: could not get {many} on screen; it showed {shown()}")
        crashes.extend(d.crashes(PKG))
        boot = d.boot_seconds
except droid.Unbootable as e:
    done("invalid", [str(e)])
if crashes:
    why.append(f"crashed: {crashes[:3]}")
verdict(checks, why, seconds=round(time.monotonic() - started), boot_seconds=boot)
