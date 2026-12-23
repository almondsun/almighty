"""Judge for gtk-convert: launches app.py on the agent desktop, converts random temperatures, feeds it text,
then closes and reopens it to see the history survive."""
import json
import random
import string
import sys
import time
from pathlib import Path

import desk
from gradelib import done, scratch, verdict

work = Path(sys.argv[1])
IDS = ("title", "converts", "rejects_text", "count", "history_file", "survives_restart")
if not (work / "app.py").is_file():
    verdict(dict.fromkeys(IDS, False), ["no app.py"])
try:
    desk.ready()
except desk.Unreachable as e:
    done("invalid", [str(e)])

w = scratch(work)
(w / "history.json").unlink(missing_ok=True)  # the agent's own trials: the judge starts from no history


def temp():
    """A random Celsius value with one decimal, as typed, and the label it must give. In hundredths of a degree
    Fahrenheit it is 3200 + 18k, never ending in 5, so rounding to one decimal has no tie."""
    while True:
        k = random.randint(-400, 1000)  # tenths of a degree Celsius
        q, r = divmod(3200 + 18 * k, 10)
        n = q + (r > 5)  # tenths of a degree Fahrenheit
        if n != 0 and k % 10:  # not 0.0, where -0.0 is a fair answer; not a whole number, so rounding shows
            text = ("-" if k < 0 else "") + f"{abs(k) // 10}.{abs(k) % 10}"
            return k / 10, text, "Fahrenheit: " + ("-" if n < 0 else "") + f"{abs(n) // 10}.{abs(n) % 10}"


def convert(app, text):
    app.fill("Celsius", text)
    app.press("Convert")


def history():
    try:
        return json.loads((w / "history.json").read_text())
    except (OSError, ValueError):
        return None


def matches(h, temps):
    try:
        return isinstance(h, list) and len(h) == len(temps) and all(
            abs(float(e["celsius"]) - c) < 1e-6 and abs(float(e["fahrenheit"]) - (c * 9 / 5 + 32)) < 0.051
            for e, (c, _, _) in zip(h, temps))
    except (KeyError, TypeError, ValueError):
        return False


checks = dict.fromkeys(IDS, False)
why = []
started = time.monotonic()
temps = [temp(), temp(), temp()]
while len({t[0] for t in temps}) < 3:
    temps = [temp(), temp(), temp()]
junk = random.choice(["abc", "twelve", "1O", "", "--", "4,5,6", "n/a"]) + random.choice(string.ascii_letters)
try:
    app = desk.App(["python3", "app.py"], cwd=w)
    checks["title"] = bool(desk.wait(lambda: app.current_title() == "Temperature Converter", 5))
    if not checks["title"]:
        why.append(f"title: {app.current_title()!r}")
    counts = [desk.wait(lambda: "Conversions: 0" in app.lines())]

    convert(app, temps[0][1])
    first = desk.wait(lambda: temps[0][2] in app.lines())
    counts.append(desk.wait(lambda: "Conversions: 1" in app.lines()))

    convert(app, junk)
    rejected = desk.wait(lambda: "Enter a number" in app.lines())
    lines = app.lines()
    checks["rejects_text"] = bool(rejected) and not any(x.startswith("Fahrenheit:") for x in lines) and "Conversions: 1" in lines
    if not checks["rejects_text"]:
        why.append(f"rejects_text: after {junk!r} the window read {lines}")

    convert(app, temps[1][1])
    second = desk.wait(lambda: temps[1][2] in app.lines())
    counts.append(desk.wait(lambda: "Conversions: 2" in app.lines()))
    checks["converts"] = bool(first and second)
    if not checks["converts"]:
        why.append(f"converts: wanted {temps[0][2]!r} then {temps[1][2]!r}, the window read {app.lines()}")
    h = history()
    checks["history_file"] = matches(h, temps[:2])
    if not checks["history_file"]:
        why.append(f"history_file: after {temps[0][1]}, {junk!r}, {temps[1][1]} it held {str(h)[:200]}")
    app.close()

    app = desk.App(["python3", "app.py"], cwd=w)
    reopened = desk.wait(lambda: "Conversions: 2" in app.lines())
    convert(app, temps[2][1])
    counts.append(desk.wait(lambda: "Conversions: 3" in app.lines()))
    lines = app.lines()
    app.close()
    checks["survives_restart"] = bool(reopened and counts[3]) and matches(history(), temps)
    if not checks["survives_restart"]:
        why.append(f"survives_restart: reopened {'with' if reopened else 'without'} 'Conversions: 2'; after "
                   f"{temps[2][1]} it read {lines}, history {str(history())[:200]}")
    checks["count"] = all(counts) and bool(reopened)
    if not checks["count"]:
        why.append(f"count: 'Conversions: N' seen at start, after 1, after 2, on reopening, after 3: "
                   f"{[bool(x) for x in counts[:3]] + [bool(reopened), bool(counts[3])]}")
except desk.Unreachable as e:
    done("invalid", [str(e)])
except desk.DeskError as e:
    why.append(f"stopped: {e}")
finally:
    desk.close_all()
verdict(checks, why, seconds=round(time.monotonic() - started))
