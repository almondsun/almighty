# The menu judge's test, one phase per Godot run (args.phase): "first" on a fresh user:// (main scene, buttons,
# options panel, default volume, saving a volume, Start), "second" on the same user:// (the volume reloads,
# from the game's own save and from a file the judge writes), "quit" (the Quit button ends the game).
extends "res://__judge__/base.gd"

const MENU := "res://scenes/menu.tscn"
const GAME := "res://scenes/game.tscn"
const SETTINGS := "user://settings.cfg"


func button(n: String) -> Variant:
	var b = find(n)
	return b if b is Button and b.is_visible_in_tree() else null


func slider_after_options() -> Variant:
	"""Clicks Options and returns what the Volume slider shows: null when there is no visible one."""
	var o = button("Options")
	if o == null:
		return null
	await click(o)
	await frames(3)
	var s = find("Volume")
	if not (s is HSlider and s.is_visible_in_tree()):
		return null
	return s.value


func run() -> void:
	var phase: String = args.get("phase", "")
	if phase == "first":
		await first()
	elif phase == "second":
		await second()
	elif phase == "quit":
		if await open(MENU) == null:
			return
		var q = button("Quit")
		if q == null:
			return
		out["quit_clicked"] = true
		await click(q)
		await frames(30)
		out["still_running"] = true


func first() -> void:
	var main := str(ProjectSettings.get_setting("application/run/main_scene", ""))
	if main.begins_with("uid://"):
		main = ResourceUID.get_id_path(ResourceUID.text_to_id(main))
	out["main_scene"] = main
	out["file_before"] = FileAccess.file_exists(SETTINGS)
	if await open(MENU) == null:
		return
	out["buttons"] = {}
	for n in ["Start", "Options", "Quit"]:
		out["buttons"][n] = button(n) != null
	var panel = find("OptionsPanel")
	out["panel_exists"] = panel is Control
	out["panel_hidden_at_start"] = panel is Control and not panel.is_visible_in_tree()
	out["slider_default"] = await slider_after_options()
	panel = find("OptionsPanel")
	out["panel_shown"] = panel is Control and panel.is_visible_in_tree()
	var s = find("Volume")
	if s is HSlider:
		out["slider_range"] = [s.min_value, s.max_value, s.step]
		s.value = float(args["volume"])
		await frames(5)
		var cfg := ConfigFile.new()
		out["saved"] = cfg.get_value("audio", "volume", null) if cfg.load(SETTINGS) == OK else null
	await open(MENU)
	var st = button("Start")
	if st:
		await click(st)
		await frames(10)
		out["after_start"] = current_scene.scene_file_path if current_scene else null


func second() -> void:
	if await open(MENU) == null:
		return
	out["reloaded"] = await slider_after_options()
	var cfg := ConfigFile.new()
	cfg.set_value("audio", "volume", int(args["volume2"]))
	cfg.save(SETTINGS)
	if await open(MENU) == null:
		return
	out["reloaded2"] = await slider_after_options()
