"""Judge for godot-again: four headless runs of a hidden test on a copy of the project (lib/godot.py). The first
plays a round, PlayAgain and a second round; the other three share their own user:// (a fresh home), so the best
score must survive quitting and starting again, and must not go down after a worse round."""
import os
import random
import re
import sys
import tempfile
from pathlib import Path

import godot
from gradelib import done, verdict

work, case = Path(sys.argv[1]), Path(sys.argv[2])
proj, home = godot.project(work)
test = case / "hidden" / "test.gd"
rng = random.Random()
seed = rng.randrange(1, 10**6)
why = []


def phase(name, at, **params):
    res, log = godot.test(proj, at, test, {"phase": name, "seed": seed, **params}, timeout=300)
    if res is None:
        why.append(f"{name} run printed no result: " + " | ".join(godot.errors(log) or [log[-300:]]))
        return {}
    if not res.get("finished"):
        why.append(f"{name} run stopped early (watchdog: {bool(res.get('watchdog'))}): " + " | ".join(godot.errors(log)))
    ud = res.get("user_dir")
    if ud and not os.path.realpath(ud).startswith(os.path.realpath(at) + os.sep):
        done("invalid", [f"user:// of the {name} run is {ud}, outside the judge's home {at}"])
    return res


r = phase("rounds", home)
bhome = Path(tempfile.mkdtemp(prefix="godot-best-"))
total = r.get("total") or 8
a = rng.randrange(3, total + 1)
b = rng.randrange(0, a)
b1 = phase("best1", bhome, a=a)
b2 = phase("best2", bhome, b=b)
b3 = phase("best3", bhome)


def num(label, word):
    m = re.fullmatch(word + r": (\d+)", label or "")
    return int(m.group(1)) if m else None


def near(p, q, tol):
    return p is not None and q is not None and abs(p[0] - q[0]) <= tol and abs(p[1] - q[1]) <= tol


def ends(t):
    return isinstance(t, (int, float)) and 29.5 <= t <= 30.5


checks = {}

# moves
want = {"ui_right": (1, 0), "ui_left": (-1, 0), "ui_up": (0, -1), "ui_down": (0, 1)}
move = r.get("move", {})
checks["moves"] = True
for act, (ux, uy) in want.items():
    m = move.get(act)
    if not m:
        checks["moves"] = False
        why.append(f"moves: no Player to move for {act}")
        continue
    dx, dy = m["d"]
    expect = 200 * m["t"]
    along, across = dx * ux + dy * uy, abs(dx * uy) + abs(dy * ux)
    if abs(along - expect) > 0.02 * expect or across > 1 or m["idle"] > 0.5 or m["after"] > 0.5:
        checks["moves"] = False
        why.append(f"moves: {act} moved ({dx:.1f}, {dy:.1f}) px in {m['t']:.3f} s, want {expect:.1f} px along it; "
                   f"{m['idle']:.1f} px before any input, {m['after']:.1f} px after releasing it")

# round 1
steps = r.get("r1_steps") or []
checks["collects"] = len(steps) >= 2 and all(s["gone"] for s in steps)
if not checks["collects"]:
    why.append(f"collects: touched {len(steps)} gems, still there: {[i for i, s in enumerate(steps) if not s['gone']]}")
labels = [r.get("r1_score0")] + [s["label"] for s in steps]
expect = [f"Score: {i}" for i in range(len(steps) + 1)]
checks["score_label"] = len(steps) >= 2 and labels == expect
if not checks["score_label"]:
    why.append(f"score_label: saw {labels}, want {expect}")

n1, t1 = r.get("r1_time_n") or [None, None]
checks["countdown"] = r.get("r1_time0") == "Time: 30" and n1 is not None and t1 == f"Time: {30 - n1}"
if not checks["countdown"]:
    why.append(f"countdown: TimeLabel read {r.get('r1_time0')!r} at the start, {t1!r} after {n1}.5 s")

checks["round_ends"] = (ends(r.get("r1_end")) and r.get("r1_over0") is False and r.get("r1_over_end") is True
                        and r.get("r1_time_end") == "Time: 0")
if not checks["round_ends"]:
    why.append(f"round_ends: GameOver shown at the start {r.get('r1_over0')}, showed after {r.get('r1_end')} s "
               f"(want 30), TimeLabel then {r.get('r1_time_end')!r}")

moved = r.get("stopped_moved")
checks["player_stops"] = isinstance(moved, (int, float)) and moved < 1
if not checks["player_stops"]:
    why.append(f"player_stops: after the round ended, holding ui_right for 0.5 s moved the player {moved} px")

# Play again
checks["play_again_resets_score"] = num(r.get("r1_score_end"), "Score") not in (None, 0) and r.get("r2_score0") == "Score: 0"
if not checks["play_again_resets_score"]:
    why.append(f"play_again_resets_score: ScoreLabel read {r.get('r1_score_end')!r} at the end, {r.get('r2_score0')!r} after PlayAgain")
checks["play_again_spawn"] = near(r.get("r2_player"), r.get("r2_spawn"), 4)
if not checks["play_again_spawn"]:
    why.append(f"play_again_spawn: after PlayAgain the player is at {r.get('r2_player')}, Spawn at {r.get('r2_spawn')}")
checks["play_again_hides"] = r.get("r2_over0") is False
if not checks["play_again_hides"]:
    why.append(f"play_again_hides: GameOver shown after PlayAgain: {r.get('r2_over0')}")
g1, g2 = sorted(map(tuple, r.get("r1_gems") or [])), sorted(map(tuple, r.get("r2_gems") or []))
checks["gems_back"] = bool(g1) and len(g1) == len(g2) and all(near(p, q, 1) for p, q in zip(g1, g2))
if not checks["gems_back"]:
    why.append(f"gems_back: {len(g1)} gems at the start, {len(g2)} after PlayAgain")

# round 2
m2 = r.get("r2_move")
checks["second_round_moves"] = False
if m2:
    dx, dy = m2["d"]
    sign = 1 if m2["dir"] == "ui_right" else -1
    expect = 200 * m2["t"] * sign
    checks["second_round_moves"] = abs(dx - expect) <= 0.02 * abs(expect) and abs(dy) <= 1
if not checks["second_round_moves"]:
    why.append(f"second_round_moves: after PlayAgain, holding {m2 and m2['dir']} moved the player "
               f"{m2 and m2['d']} px in {m2 and m2['t']} s, want 200 px/s")
steps2 = r.get("r2_steps") or []
labels2 = [s["label"] for s in steps2]
expect2 = [f"Score: {i + 1}" for i in range(len(steps2))]
checks["second_round_scoring"] = bool(steps2) and all(s["gone"] for s in steps2) and labels2 == expect2
if not checks["second_round_scoring"]:
    why.append(f"second_round_scoring: in round 2 saw {labels2} (gone {[s['gone'] for s in steps2]}), want {expect2}")
n2, t2 = r.get("r2_time_n") or [None, None]
checks["second_round_time"] = (r.get("r2_time0") == "Time: 30" and n2 is not None and t2 == f"Time: {30 - n2}"
                               and ends(r.get("r2_end")))
if not checks["second_round_time"]:
    why.append(f"second_round_time: after PlayAgain TimeLabel read {r.get('r2_time0')!r}, {t2!r} after {n2}.5 s; "
               f"the round ended after {r.get('r2_end')} s (want 30)")

# best score: best1 (fresh user://, a gems), best2 (b < a gems), best3 (start only), one user://
got1 = num(b1.get("score_end"), "Score")
want1 = f"Best: {got1 if got1 is not None else a}"
checks["best_label"] = b1.get("best_start") == "Best: 0" and ends(b1.get("end")) and b1.get("best_end") == want1
if not checks["best_label"]:
    why.append(f"best_label: BestLabel read {b1.get('best_start')!r} on a fresh start, {b1.get('best_end')!r} when a "
               f"round with {b1.get('score_end')!r} ended after {b1.get('end')} s, want {want1!r}")
checks["best_survives_restart"] = (b1.get("saved") is True and b1.get("best_end") not in (None, "Best: 0")
                                   and b2.get("best_start") == b1.get("best_end"))
if not checks["best_survives_restart"]:
    why.append(f"best_survives_restart: BestLabel read {b1.get('best_end')!r} at the end of a round, "
               f"{b2.get('best_start')!r} after starting again; user://best.save written: {b1.get('saved')}")
kept = b2.get("best_start")
checks["best_only_up"] = (kept not in (None, "Best: 0") and ends(b2.get("end")) and b2.get("best_end") == kept
                          and b3.get("best_start") == kept)
if not checks["best_only_up"]:
    why.append(f"best_only_up: BestLabel read {kept!r} at the start, {b2.get('best_end')!r} after a round with "
               f"{b2.get('score_end')!r}, {b3.get('best_start')!r} after starting again")

verdict(checks, why, seed=seed, a=a, b=b)
