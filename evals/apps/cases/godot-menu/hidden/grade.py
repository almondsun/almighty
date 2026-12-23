"""Judge for godot-menu: three headless runs of a hidden test on a copy of the project (lib/godot.py), the
first two sharing user://, so the saved volume must survive a restart."""
import random
import sys
from pathlib import Path

import godot
from gradelib import verdict

work, case = Path(sys.argv[1]), Path(sys.argv[2])
proj, home = godot.project(work)
test = case / "hidden" / "test.gd"
v1, v2 = random.sample([x for x in range(1, 100) if x != 50], 2)
why = []


def phase(name, **params):
    res, log = godot.test(proj, home, test, {"phase": name, **params})
    if res is None:
        why.append(f"{name} run printed no result: " + " | ".join(godot.errors(log) or [log[-300:]]))
    elif name != "quit" and not res.get("finished"):
        why.append(f"{name} run stopped early (watchdog: {bool(res.get('watchdog'))}): " + " | ".join(godot.errors(log)))
    return res or {}


a = phase("first", volume=v1)
b = phase("second", volume2=v2)
q = phase("quit")


def num(x, want):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and abs(x - want) < 1e-6


checks = {
    "main_scene": a.get("main_scene") == "res://scenes/menu.tscn",
    "buttons": a.get("buttons") == {"Start": True, "Options": True, "Quit": True},
    "start": a.get("after_start") == "res://scenes/game.tscn",
    "options_panel": bool(a.get("panel_hidden_at_start") and a.get("panel_shown") and a.get("slider_range") == [0, 100, 1]),
    "volume_default": not a.get("file_before") and num(a.get("slider_default"), 100),
    "volume_saved": num(a.get("saved"), v1),
    "volume_loaded": num(b.get("reloaded"), v1) and num(b.get("reloaded2"), v2),
    "quit": bool(q.get("quit_clicked")) and not q.get("still_running") and not q.get("watchdog"),
}
seen = {
    "main_scene": f"main scene is {a.get('main_scene')!r}",
    "buttons": f"visible buttons {a.get('buttons')}",
    "start": f"after clicking Start the scene is {a.get('after_start')!r}",
    "options_panel": f"OptionsPanel exists={a.get('panel_exists')} hidden at start={a.get('panel_hidden_at_start')} "
                     f"shown after Options={a.get('panel_shown')}, Volume range {a.get('slider_range')}",
    "volume_default": f"with no settings file the slider shows {a.get('slider_default')}",
    "volume_saved": f"after setting {v1}, settings.cfg audio/volume is {a.get('saved')!r}",
    "volume_loaded": f"after a restart the slider shows {b.get('reloaded')} (want {v1}); with {v2} in the file, {b.get('reloaded2')}",
    "quit": f"clicking Quit: clicked={q.get('quit_clicked')}, still running={q.get('still_running')}",
}
verdict(checks, why + [f"{k}: {seen[k]}" for k, ok in checks.items() if not ok])
