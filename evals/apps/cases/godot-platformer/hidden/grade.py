"""Judge for godot-platformer: runs a hidden headless test on a copy of the project (lib/godot.py) and checks
walking, jumping, gems and the score label, the fall reset and the restart button against the prompt."""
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


def near(a, b, tol):
    return a is not None and b is not None and abs(a[0] - b[0]) <= tol and abs(a[1] - b[1]) <= tol


walks = len(res.get("walk", {})) == 2
for a, sign in (("ui_right", 1), ("ui_left", -1)):
    m = res.get("walk", {}).get(a)
    if m:
        dx, dy = m["d"]
        want = 250 * m["t"] * sign
        if abs(dx - want) > 0.02 * abs(want) or abs(dy) > 1:
            walks = False
            why.append(f"walks_250: {a} moved ({dx:.1f}, {dy:.1f}) px in {m['t']:.3f} s, want {want:.1f} px")
if "walk" not in res:
    why.append("walks_250: no Player in the main scene")

rise = res.get("rise")
jumps = rise is not None and 100 <= rise <= 125  # 520² / (2·1200) ≈ 112.7 px
if not jumps:
    why.append(f"jumps: a jump from the ground rose {rise} px, want about 113")

ys = res.get("air_jump_y") or []
in_air = res.get("ground_y") is not None and res.get("air_height") is not None and res["ground_y"] - res["air_height"] > 40
no_air = len(ys) == 2 and in_air and abs(ys[0] - ys[1]) < 0.5
if not no_air:
    why.append(f"no_air_jump: a press in mid-air changed the path: y {ys} (with, without the second press)")

removed, labels = res.get("gem_removed") or [], res.get("gem_labels") or []
want = [f"Score: {i}" for i in range(len(removed) + 1)]
score = bool(removed) and all(removed) and labels == want
if not score:
    why.append(f"score_label: gems removed {removed}, labels {labels}, want {want}")

low, end, spawn = res.get("fall_lowest"), res.get("fall_end"), res.get("fall_spawn")
fall = low is not None and low < 1100 and near(end, spawn, 4) and res.get("fall_label") == res.get("fall_label0")
if not fall:
    why.append(f"fall_reset: lowest y {low}, ended at {end}, Spawn {spawn}, label {res.get('fall_label0')!r} then {res.get('fall_label')!r}")

gems = res.get("restart_gems") or [0, -1]
restart = (near(res.get("restart_player"), res.get("restart_spawn"), 4) and res.get("restart_label") == "Score: 0"
           and gems[0] == gems[1])
if not restart:
    why.append(f"restart: after clicking RestartButton the player is at {res.get('restart_player')} (Spawn "
               f"{res.get('restart_spawn')}), label {res.get('restart_label')!r}, gems {gems} (now, at the start)")

verdict({"walks_250": walks, "jumps": jumps, "no_air_jump": no_air, "score_label": score, "fall_reset": fall,
         "restart": restart}, why)
