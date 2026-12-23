"""Judge for qt-inventory: seeds inventory.json with random items, launches inventory.py on the agent desktop,
adds, rejects a bad quantity, deletes a middle row, and reopens it to see the list survive."""
import json
import random
import string
import sys
import time
from pathlib import Path

import desk
from gradelib import done, scratch, verdict

ERROR = "Quantity must be a whole number above 0"
work = Path(sys.argv[1])
IDS = ("title", "loads", "adds", "rejects_quantity", "deletes", "saves", "survives_restart")
if not (work / "inventory.py").is_file():
    verdict(dict.fromkeys(IDS, False), ["no inventory.py"])
try:
    desk.ready()
except desk.Unreachable as e:
    done("invalid", [str(e)])

w = scratch(work)
words = ["bolts", "washers", "gears", "valves", "rivets", "cables", "pulleys", "clamps", "springs", "fuses"]


def name():
    return f"{random.choice(words)} {''.join(random.choices(string.ascii_lowercase, k=4))}"


def row(e):
    return f"{e['item']}: {e['quantity']}"


# Seeded rows, then one added, are out of alphabetical order, and the row deleted is not the one a sorted view
# would show there, so a list sorted for display shows up in both.
while True:
    seed = [{"item": name(), "quantity": random.randint(1, 500)} for _ in range(4)]
    new = {"item": name(), "quantity": random.randint(1, 99)}
    full = seed + [new]
    gone = random.randint(1, 3)
    names = [e["item"] for e in full]
    if len(set(names)) == 5 and sorted(names, key=str.lower)[gone] != names[gone] and sorted(names[:4]) != names[:4]:
        break
(w / "inventory.json").write_text(json.dumps(seed, indent=2))
left = full[:gone] + full[gone + 1:]
junk = [random.choice(["two", "2.5", "4x", "ten", "1e3"]), random.choice(["0", "-3", "-12"])]  # not a number, not above 0


def rows(app):
    return [c["name"] for c in app.controls("list item")]


def shows(app, entries):
    """True when the list and the total show exactly these entries."""
    total = f"Total items: {sum(e['quantity'] for e in entries)}"
    return rows(app) == [row(e) for e in entries] and total in app.lines()


def stored():
    try:
        return json.loads((w / "inventory.json").read_text())
    except (OSError, ValueError):
        return None


checks = dict.fromkeys(IDS, False)
why = []
started = time.monotonic()
try:
    app = desk.App(["python3", "inventory.py"], cwd=w)
    checks["title"] = bool(desk.wait(lambda: app.current_title() == "Inventory", 5))
    if not checks["title"]:
        why.append(f"title: {app.current_title()!r}")
    checks["loads"] = bool(desk.wait(lambda: shows(app, seed)))
    if not checks["loads"]:
        why.append(f"loads: wanted {[row(e) for e in seed]}, saw {rows(app)} and {app.lines()}")

    app.fill("Item", new["item"])
    app.fill("Quantity", str(new["quantity"]))
    app.press("Add")
    checks["adds"] = bool(desk.wait(lambda: shows(app, full)))
    if not checks["adds"]:
        why.append(f"adds: after adding {row(new)!r} saw {rows(app)} and {app.lines()}")
    saved_add = stored() == full

    # Not a number first, while no message is showing, then a number that is not above 0.
    before, seen = rows(app), []
    for bad in junk:
        app.fill("Item", name())
        app.fill("Quantity", bad)
        app.press("Add")
        seen.append(bool(desk.wait(lambda: ERROR in app.lines(), 5)) and rows(app) == before and app.pid in app.running())
    checks["rejects_quantity"] = all(seen)
    if not checks["rejects_quantity"]:
        why.append(f"rejects_quantity: quantities {junk} refused with the message: {seen}; rows before {before}, "
                   f"after {rows(app)}")

    target = row(full[gone])
    app.press(target, "list item")
    app.press("Remove")
    checks["deletes"] = bool(desk.wait(lambda: shows(app, left)))
    if not checks["deletes"]:
        why.append(f"deletes: selected {target!r}, then saw {rows(app)} and {app.lines()}")
    checks["saves"] = saved_add and stored() == left
    if not checks["saves"]:
        why.append(f"saves: inventory.json after the add {'matched' if saved_add else 'did not match'}; "
                   f"after the delete {str(stored())[:300]}")
    app.close()

    app = desk.App(["python3", "inventory.py"], cwd=w)
    checks["survives_restart"] = bool(desk.wait(lambda: shows(app, left)))
    if not checks["survives_restart"]:
        why.append(f"survives_restart: wanted {[row(e) for e in left]}, saw {rows(app)} and {app.lines()}")
    app.close()
except desk.Unreachable as e:
    done("invalid", [str(e)])
except desk.DeskError as e:
    why.append(f"stopped: {e}")
finally:
    desk.close_all()
verdict(checks, why, seconds=round(time.monotonic() - started))
