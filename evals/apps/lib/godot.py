"""Helpers for the Godot judges: a writable, imported copy of the project, and hidden GDScript tests run on it
headless. A test extends BASE (res://__judge__/base.gd); it prints one line, a per-run nonce followed by its JSON result, and
a run without that line counts as failed (Godot's exit code can stay 0 after script errors)."""
import json
import os
import secrets
import shutil
import tempfile
from pathlib import Path

import gradelib

GODOT = shutil.which("godot") or "/usr/bin/godot"


def env(home):
    """A writable home for Godot's editor data and user://; tests that share `home` share user://."""
    home = Path(home)
    for d in ("data", "config", "cache"):
        (home / d).mkdir(parents=True, exist_ok=True)
    return {"HOME": str(home), "XDG_DATA_HOME": str(home / "data"), "XDG_CONFIG_HOME": str(home / "config"),
            "XDG_CACHE_HOME": str(home / "cache")}


def project(work, home=None):
    """A writable copy of the project in `work` (the folder with project.godot), imported once.
    Returns (copy, home); a missing project.godot ends the judge with `wrong`."""
    if not (Path(work) / "project.godot").is_file():
        gradelib.done("wrong", ["no project.godot in the project folder"])
    copy = gradelib.scratch(work)
    shutil.rmtree(copy / "__judge__", ignore_errors=True)
    home = Path(home or tempfile.mkdtemp(prefix="godot-home-"))
    code, out, err = gradelib.run([GODOT, "--headless", "--path", str(copy), "--import"], timeout=180, env=env(home))
    if code == 124:
        gradelib.done("invalid", ["godot --import timed out"])
    return copy, home


def test(proj, home, script, params=None, timeout=90):
    """Runs a hidden test script against the project copy. Returns (result dict or None, log tail)."""
    d = Path(proj) / "__judge__"
    d.mkdir(exist_ok=True)
    (d / "base.gd").write_text(BASE)
    shutil.copy(script, d / Path(script).name)
    nonce = "JUDGE-" + secrets.token_hex(6) + ":"
    arg = json.dumps({"nonce": nonce, "watchdog_ms": int(timeout * 1000 * 0.8), **(params or {})})
    code, out, err = gradelib.run([GODOT, "--headless", "--fixed-fps", "60", "--path", str(proj),
                                   "--script", f"res://__judge__/{Path(script).name}", "--", arg],
                                  timeout=timeout, env=env(home))
    log = (out + err)[-1200:]
    for line in reversed(out.splitlines()):
        if line.startswith(nonce):
            try:
                return json.loads(line[len(nonce):]), log
            except ValueError:
                break
    return None, log


def errors(log):
    """The script errors in a log tail, for the why list."""
    return [x.strip() for x in log.splitlines() if "ERROR" in x or "SCRIPT ERROR" in x][:3]


BASE = r'''# The base of the hidden Godot tests, written by lib/godot.py into the project as res://__judge__/base.gd.
# A test extends it and overrides run(), a coroutine that fills `out`; the result prints from _finalize, so it
# prints even when the game quits the tree itself, and a watchdog ends a test that hangs.
extends SceneTree

var args := {}
var out := {}
var _start := 0


func _initialize() -> void:
	var ua := OS.get_cmdline_user_args()
	if ua.size() > 0:
		args = JSON.parse_string(ua[0])
	_start = Time.get_ticks_msec()
	var w = ProjectSettings.get_setting("display/window/size/viewport_width", 1152)
	var h = ProjectSettings.get_setting("display/window/size/viewport_height", 648)
	DisplayServer.window_set_size(Vector2i(w, h))  # headless starts at 64x64, too small for clicks
	_main()


func _main() -> void:
	await run()
	out["finished"] = true
	quit()


func run() -> void:
	pass


func _process(_delta: float) -> bool:
	if Time.get_ticks_msec() - _start > int(args.get("watchdog_ms", 30000)):
		out["watchdog"] = true
		quit()
	return false


func _finalize() -> void:
	print(str(args.get("nonce", "")) + JSON.stringify(out))


# --- scenes and nodes

func open(path: String) -> Node:
	"""Changes to a scene file the way the game would, and returns it once it is ready."""
	if change_scene_to_file(path) != OK:
		return null
	await process_frame
	await process_frame
	return current_scene


func open_with(path: String, prepare: Callable) -> Node:
	"""Changes to a scene file after `prepare` has changed a copy of it (removed nodes, say), so the game's
	own _ready sees the changed scene as the current one."""
	var packed = load(path)
	if packed == null:
		return null
	var inst: Node = packed.instantiate()
	prepare.call(inst)
	var changed := PackedScene.new()
	var ok := changed.pack(inst)
	inst.free()
	if ok != OK or change_scene_to_packed(changed) != OK:
		return null
	await process_frame
	await process_frame
	return current_scene


func find(name: String) -> Node:
	"""A node of the current scene by name, at any depth, or null."""
	if current_scene == null:
		return null
	if current_scene.name == name:
		return current_scene
	return current_scene.find_child(name, true, false)


func alive(n) -> bool:
	return n != null and is_instance_valid(n) and n.is_inside_tree()


# --- time and input

func phys(n: int) -> void:
	for i in n:
		await physics_frame


func frames(n: int) -> void:
	for i in n:
		await process_frame


func seconds(physics_frames: int) -> float:
	return float(physics_frames) / Engine.physics_ticks_per_second


func action(name: String, pressed: bool) -> void:
	var e := InputEventAction.new()
	e.action = name
	e.pressed = pressed
	e.strength = 1.0 if pressed else 0.0
	Input.parse_input_event(e)


func release_all() -> void:
	for a in ["ui_left", "ui_right", "ui_up", "ui_down", "ui_accept"]:
		action(a, false)


func click(c: Control) -> void:
	"""A left click at the centre of a control, through the viewport like a mouse."""
	var p := c.get_global_rect().get_center()
	var m := InputEventMouseMotion.new()
	m.position = p
	m.global_position = p
	root.push_input(m)
	await process_frame
	for down in [true, false]:
		var b := InputEventMouseButton.new()
		b.button_index = MOUSE_BUTTON_LEFT
		b.pressed = down
		b.position = p
		b.global_position = p
		root.push_input(b)
		await process_frame


func vec(v: Vector2) -> Array:
	return [v.x, v.y]
'''
