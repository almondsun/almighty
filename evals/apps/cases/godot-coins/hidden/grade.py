"""Judge for godot-coins: runs a hidden headless test on a copy of the project (lib/godot.py) and checks
movement speed, coin pickup, the score label and the win label against the prompt."""
import random
import sys
from pathlib import Path

import godot
from gradelib import verdict

work, case = Path(sys.argv[1]), Path(sys.argv[2])
proj, home = godot.project(work)
res, log = godot.test(proj, home, case / "hidden" / "test.gd", {"seed": random.randrange(1, 10**6)})
why = []
if res is None:
    why.append("the test printed no result: " + " | ".join(godot.errors(log) or [log[-300:]]))
    res = {}
elif not res.get("finished"):
    why.append(f"the test stopped early (watchdog: {bool(res.get('watchdog'))}): " + " | ".join(godot.errors(log)))

want = {"ui_right": (1, 0), "ui_left": (-1, 0), "ui_up": (0, -1), "ui_down": (0, 1)}
move = res.get("move", {})
fast, still = True, True
for a, (ux, uy) in want.items():
    m = move.get(a)
    if not m:
        fast = still = False
        why.append(f"moves_200: no Player to move for {a}")
        continue
    dx, dy = m["d"]
    expect = 200 * m["t"]
    along, across = dx * ux + dy * uy, abs(dx * uy) + abs(dy * ux)
    if abs(along - expect) > 0.02 * expect or across > 1:
        fast = False
        why.append(f"moves_200: {a} moved ({dx:.1f}, {dy:.1f}) px in {m['t']:.3f} s, want {expect:.1f} px along it")
    if m["idle"] > 0.5 or m["after"] > 0.5:
        still = False
        why.append(f"stands_still: moved {m['idle']:.1f} px before any input, {m['after']:.1f} px after releasing {a}")

steps = res.get("steps") or []
total = res.get("total", 0)
removed = bool(steps) and len(steps) == total and all(s["removed"] for s in steps)
if steps and not removed:
    why.append(f"coin_removed: coins still in the scene after touching: {[i for i, s in enumerate(steps) if not s['removed']]}")
labels = [res.get("score0")] + [s["label"] for s in steps] + [res.get("score_end")]
expect = ["Score: 0"] + [f"Score: {i + 1}" for i in range(len(steps))] + [f"Score: {total}"]
score = bool(steps) and labels == expect
if steps and not score:
    why.append(f"score_label: saw {labels}, want {expect}")
wins = [res.get("win0")] + [s["win"] for s in steps]
win = (bool(steps) and res.get("win_exists") is True and wins == [False] * len(steps) + [True]
       and steps[-1]["win_text"] == "You win!")
if steps and not win:
    why.append(f"win_label: exists={res.get('win_exists')}, visible per coin {wins}, last text {steps[-1]['win_text']!r}")

verdict({"moves_200": fast, "stands_still": still, "coin_removed": removed, "score_label": score, "win_label": win},
        why, coins=total)
