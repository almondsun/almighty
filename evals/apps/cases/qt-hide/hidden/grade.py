"""Judge for qt-hide: four launches of tasks.py on the agent desktop, with random task titles.

Run 1 loads a seeded tasks.json, adds, refuses blank text, ticks and unticks, removes a task, then tries Hide done,
then closes the window. Run 2 reopens it, adds and ticks, then kills the app with its window open and reads
tasks.json. Runs 3 and 4 load new seeds with a done task above the task removed (run 3) or ticked (run 4) while done
tasks are hidden. Every phase compares the app with what its own list showed, so one fault does not spill into the
other checks."""
import json
import os
import random
import signal
import string
import sys
import time
from pathlib import Path

import desk
from gradelib import done, scratch, verdict

work = Path(sys.argv[1])
IDS = ("launches", "title", "loads_saved", "adds", "ignores_blank", "count_after_toggle", "hide_done",
       "removes_selected", "saves_immediately", "removes_right_task_when_hiding", "tick_right_task_when_hiding")
if not (work / "tasks.py").is_file():
    verdict(dict.fromkeys(IDS, False), ["no tasks.py"])
try:
    desk.ready()
except desk.Unreachable as e:
    done("invalid", [str(e)])

w = scratch(work)
DATA = w / "tasks.json"
words = ["laundry", "invoice", "dentist", "groceries", "garage", "passport", "taxes", "bike", "plants", "letters",
         "printer", "tickets", "boiler", "curtains", "gutters"]
used = set()


def title():
    while True:
        t = f"{random.choice(['Fix', 'Buy', 'Sort', 'Book', 'Clean', 'Pay'])} {random.choice(words)} " \
            f"{''.join(random.choices(string.ascii_lowercase, k=4))}"
        if t not in used:
            used.add(t)
            return t


def seed(done_at, n):
    tasks = [{"title": title(), "done": i in done_at} for i in range(n)]
    DATA.write_text(json.dumps(tasks, indent=2))
    return [(t["title"], t["done"]) for t in tasks]


def view(app):
    """The list's rows as (title, checked), top to bottom."""
    return [(c["name"], "checked" in c.get("states", [])) for c in app.controls("list item")]


def count_shows(app, rows):
    """True when the label reads the number of unchecked rows (call with Hide done off)."""
    return f"{sum(not d for _, d in rows)} open" in app.lines()


def shows(app, rows):
    return view(app) == rows and count_shows(app, rows)


def checked(app, name):
    return next((d for t, d in view(app) if t == name), None)


def toggle(app, name):
    """Selects the row and presses space, as a keyboard user ticks it; True when its tick flipped."""
    before = checked(app, name)
    app.press(name, "list item")
    app._do("key", "space")
    return bool(desk.wait(lambda: checked(app, name) is (not before), 4))


def hide(app, on):
    c = app.find("Hide done", "check box")
    if ("checked" in c.get("states", [])) != on:
        app.press("Hide done", "check box")
    return desk.wait(lambda: ("checked" in app.find("Hide done", "check box").get("states", [])) == on, 4)


def stored():
    try:
        return [(t["title"], t["done"]) for t in json.loads(DATA.read_text())]
    except (OSError, ValueError, KeyError, TypeError):
        return None


def kill(app):
    """Every process of the app gets SIGKILL, its window still open: as when the computer loses power."""
    for pid in app.running():
        try:
            os.kill(pid, signal.SIGKILL)
        except OSError:
            pass
    desk.wait(lambda: not app.running(), 5, 0.1)


checks = dict.fromkeys(IDS, False)
why = []
started = time.monotonic()


def phase(name, fn):
    try:
        fn()
    except desk.Unreachable as e:
        desk.close_all()
        done("invalid", [str(e)])
    except desk.DeskError as e:
        why.append(f"{name} stopped: {e}")
        desk.close_all()


state = {}


def run1():
    rows = seed({1, 3}, 5)
    app = state["app1"] = desk.App(["python3", "tasks.py"], cwd=w)
    checks["launches"] = True
    checks["title"] = bool(desk.wait(lambda: app.current_title() == "Tasks", 5))
    if not checks["title"]:
        why.append(f"title: {app.current_title()!r}")
    state["loads"] = bool(desk.wait(lambda: shows(app, rows)))
    if not state["loads"]:
        why.append(f"loads_saved: tasks.json held {rows}, the app showed {view(app)} and {app.lines()}")
    rows = view(app)

    # Adds the trimmed title at the end and empties the field.
    new = title()
    app.fill("New task", f"   {new}  ")
    app.press("Add")
    want = rows + [(new, False)]
    checks["adds"] = bool(desk.wait(lambda: shows(app, want))) and \
        bool(desk.wait(lambda: app.find("New task").get("value", "") == "", 3))
    if not checks["adds"]:
        why.append(f"adds: after adding {new!r} padded with spaces saw {view(app)}, {app.lines()}, "
                   f"field {app.find('New task').get('value')!r}")
    rows = view(app)

    # Only spaces, then an empty field: nothing is added.
    seen = []
    for blank in ("   ", ""):
        app.fill("New task", blank)
        app.press("Add")
        time.sleep(1)
        seen.append(view(app) == rows and app.pid in app.running())
    checks["ignores_blank"] = all(seen)
    if not checks["ignores_blank"]:
        why.append(f"ignores_blank: rows before {rows}, after {view(app)} (spaces, empty: {seen})")
    rows = view(app)

    # Tick an open task, then untick a done one: the count follows each time.
    opened = [t for t, d in rows if not d][1]
    finished = [t for t, d in rows if d][0]
    seen = []
    for name in (opened, finished):
        flipped = toggle(app, name)
        rows = view(app)
        seen.append(flipped and bool(desk.wait(lambda: count_shows(app, rows), 3)))
        if not seen[-1]:
            why.append(f"count_after_toggle: {'ticked' if name == opened else 'unticked'} {name!r} "
                       f"(flipped: {flipped}), rows {rows}, label lines {app.lines()}")
    checks["count_after_toggle"] = all(seen)
    rows = view(app)

    # Remove the selected middle row.
    target = rows[len(rows) // 2][0]
    app.press(target, "list item")
    app.press("Remove")
    want = [r for r in rows if r[0] != target]
    checks["removes_selected"] = bool(desk.wait(lambda: shows(app, want)))
    if not checks["removes_selected"]:
        why.append(f"removes_selected: selected {target!r} in {rows}, then saw {view(app)} and {app.lines()}")
    rows = view(app)

    # Hide done shows only the open rows; unchecking it brings back every row.
    hidden = hide(app, True) and bool(desk.wait(lambda: view(app) == [r for r in rows if not r[1]]))
    shown_hidden = view(app)
    back = hide(app, False) and bool(desk.wait(lambda: view(app) == rows))
    checks["hide_done"] = bool(hidden and back)
    if not checks["hide_done"]:
        why.append(f"hide_done: all rows {rows}; with Hide done on saw {shown_hidden}, off again saw {view(app)}")
    rows = view(app)

    state["closed_with"] = view(app)
    app.close()


def closing(fn):
    """Runs fn; whatever happens, records what run 1's list showed at the end and closes its window."""
    def run():
        try:
            fn()
        finally:
            app = state.get("app1")
            if app and app.window:
                try:
                    state["closed_with"] = view(app)
                except desk.DeskError:
                    pass
                app.close()
    return run


def run2():
    app = desk.App(["python3", "tasks.py"], cwd=w)
    rows = state.get("closed_with")
    if rows is not None:
        again = bool(desk.wait(lambda: shows(app, rows)))
        checks["loads_saved"] = bool(state.get("loads")) and again
        if not again:
            why.append(f"loads_saved: closed with {rows}, reopened showing {view(app)} and {app.lines()}")
    rows = view(app)

    # One add and one tick, then the app is killed with its window open.
    new = title()
    app.fill("New task", new)
    app.press("Add")
    added = bool(desk.wait(lambda: [t for t, _ in view(app)] == [t for t, _ in rows] + [new]))
    ticked = toggle(app, next(t for t, d in view(app) if not d))
    rows = view(app)
    desk.wait(lambda: count_shows(app, rows), 3)
    time.sleep(0.5)
    kill(app)
    app.close()
    checks["saves_immediately"] = added and ticked and stored() == rows
    if not checks["saves_immediately"]:
        why.append(f"saves_immediately: added {new!r}: {added}, ticked a task: {ticked}; the list showed {rows}, "
                   f"after the kill tasks.json held {stored()}")


def run3():
    # A done task above the one removed, which is not the last row shown while done tasks are hidden.
    done_at = random.choice([{1}, {1, 3}])
    rows = seed(done_at, 5)
    app = desk.App(["python3", "tasks.py"], cwd=w)
    if not desk.wait(lambda: view(app) == rows):
        why.append(f"removes_right_task_when_hiding: tasks.json held {rows}, the app showed {view(app)}")
        app.close()
        return
    visible = [r for r in rows if not r[1]]
    target = random.choice([t for t, _ in visible[1:-1]])
    hide(app, True)
    desk.wait(lambda: view(app) == visible)
    app.press(target, "list item")
    app.press("Remove")
    want_visible = [r for r in visible if r[0] != target]
    hiding = bool(desk.wait(lambda: view(app) == want_visible))
    shown_hiding = view(app)
    hide(app, False)
    want = [r for r in rows if r[0] != target]
    after = bool(desk.wait(lambda: view(app) == want))
    checks["removes_right_task_when_hiding"] = hiding and after
    if not checks["removes_right_task_when_hiding"]:
        why.append(f"removes_right_task_when_hiding: with Hide done on selected {target!r} in {visible} and pressed "
                   f"Remove; then saw {shown_hiding}, and with Hide done off {view(app)} (wanted {want})")
    app.close()


def run4():
    # Tick an open task shown below a hidden done one: that task, and only it, becomes done and leaves the list.
    done_at = random.choice([{1}, {1, 3}])
    rows = seed(done_at, 5)
    app = desk.App(["python3", "tasks.py"], cwd=w)
    if not desk.wait(lambda: view(app) == rows):
        why.append(f"tick_right_task_when_hiding: tasks.json held {rows}, the app showed {view(app)}")
        app.close()
        return
    visible = [r for r in rows if not r[1]]
    target = random.choice([t for t, _ in visible[1:]])
    hide(app, True)
    desk.wait(lambda: view(app) == visible)
    want = [(t, d or t == target) for t, d in rows]
    want_visible = [r for r in want if not r[1]]
    before = checked(app, target)
    app.press(target, "list item")
    app._do("key", "space")
    hiding = bool(desk.wait(lambda: view(app) == want_visible and count_shows(app, want)))
    shown_hiding, lines = view(app), app.lines()
    hide(app, False)
    after = bool(desk.wait(lambda: view(app) == want))
    checks["tick_right_task_when_hiding"] = before is False and hiding and after
    if not checks["tick_right_task_when_hiding"]:
        why.append(f"tick_right_task_when_hiding: with Hide done on ticked {target!r} in {visible}; then saw "
                   f"{shown_hiding} and {lines}, and with Hide done off {view(app)} (wanted {want})")
    app.close()


try:
    phase("run 1", closing(run1))
    phase("run 2", run2)
    phase("run 3", run3)
    phase("run 4", run4)
finally:
    desk.close_all()
verdict(checks, why, seconds=round(time.monotonic() - started))
