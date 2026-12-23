"""Judge for electron-notes: seeds notes.json with random notes, launches the app on the agent desktop with
Electron's accessibility on, adds, refuses an empty note, deletes one, and reopens it to see the notes survive."""
import json
import random
import string
import sys
import time
from pathlib import Path

import desk
from gradelib import done, scratch, verdict

work = Path(sys.argv[1])
IDS = ("title", "loads", "adds", "refuses_empty", "deletes", "saves", "survives_restart")
if not (work / "package.json").is_file():
    verdict(dict.fromkeys(IDS, False), ["no package.json"])
try:
    desk.ready()
except desk.Unreachable as e:
    done("invalid", [str(e)])

w = scratch(work)
verbs = ["call", "check", "order", "fix", "pack", "label", "count", "clean", "move", "sort"]
things = ["valves", "the shed", "bolts", "cables", "the van", "invoices", "paint", "the gate", "seeds", "tiles"]


def note():
    return f"{random.choice(verbs)} {random.choice(things)} {''.join(random.choices(string.ascii_lowercase, k=3))}"


notes = []
while len(set(notes)) != 4:
    notes = [note() for _ in range(4)]
seed, added = notes[:2], notes[2:]
gone = random.choice([1, 2])  # neither end, so deleting the first or last note instead shows
left = [n for i, n in enumerate(seed + added) if i != gone]
(w / "notes.json").write_text(json.dumps(seed))


def listed(app):
    return [c["name"][len("Delete "):] for c in app.controls() if c["role"] == "button" and c["name"].startswith("Delete ")]


def shows(app, want):
    return listed(app) == want and f"Notes: {len(want)}" in app.lines()


def stored():
    try:
        return json.loads((w / "notes.json").read_text())
    except (OSError, ValueError):
        return None


def launch():
    return desk.App(["electron", "--force-renderer-accessibility", "."], cwd=w)


checks = dict.fromkeys(IDS, False)
why = []
started = time.monotonic()
try:
    app = launch()
    checks["title"] = bool(desk.wait(lambda: app.current_title() == "Notes", 5))
    if not checks["title"]:
        why.append(f"title: {app.current_title()!r}")
    desk.wait(lambda: app.find("New note"), 15)
    checks["loads"] = bool(desk.wait(lambda: shows(app, seed)))
    if not checks["loads"]:
        why.append(f"loads: wanted {seed}, saw {listed(app)} and {app.lines()}")

    for text in added:
        app.fill("New note", text)
        app.press("Add")
        desk.wait(lambda: text in listed(app))
    checks["adds"] = bool(desk.wait(lambda: shows(app, seed + added)))
    if not checks["adds"]:
        why.append(f"adds: after adding {added} saw {listed(app)} and {app.lines()}")
    saved_add = stored() == seed + added

    seen = []
    for blank in ("", " " * random.randint(1, 4)):  # empty, then only spaces
        app.fill("New note", blank)
        app.press("Add")
        seen.append(bool(desk.wait(lambda: "Note is empty" in app.lines(), 5)) and shows(app, seed + added))
    checks["refuses_empty"] = all(seen)
    if not checks["refuses_empty"]:
        why.append(f"refuses_empty: empty, then spaces, refused with the message: {seen}; then {listed(app)} and "
                   f"{app.lines()}")

    app.press(f"Delete {(seed + added)[gone]}")
    checks["deletes"] = bool(desk.wait(lambda: shows(app, left)))
    if not checks["deletes"]:
        why.append(f"deletes: after deleting {(seed + added)[gone]!r} saw {listed(app)} and {app.lines()}")
    checks["saves"] = saved_add and bool(desk.wait(lambda: stored() == left, 3))
    if not checks["saves"]:
        why.append(f"saves: notes.json after the adds {'matched' if saved_add else 'did not match'}; "
                   f"after the delete {str(stored())[:300]}")
    app.close()

    app = launch()
    desk.wait(lambda: app.find("New note"), 15)
    checks["survives_restart"] = bool(desk.wait(lambda: shows(app, left)))
    if not checks["survives_restart"]:
        why.append(f"survives_restart: wanted {left}, saw {listed(app)} and {app.lines()}")
    app.close()
except desk.Unreachable as e:
    done("invalid", [str(e)])
except desk.DeskError as e:
    why.append(f"stopped: {e}")
finally:
    desk.close_all()
verdict(checks, why, seconds=round(time.monotonic() - started))
