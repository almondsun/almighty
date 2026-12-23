# The coins judge's test: movement speed in each direction, then collecting every coin of a level with some
# coins removed. Fills `out` with what it saw; hidden/grade.py decides.
extends "res://__judge__/base.gd"

const MAIN := "res://scenes/main.tscn"


func run() -> void:
	seed(int(args.get("seed", 1)))
	out["move"] = {}
	for dir in ["ui_right", "ui_left", "ui_up", "ui_down"]:
		await open(MAIN)
		var p = find("Player")
		if not alive(p):
			continue
		var s0: Vector2 = p.global_position
		await phys(5)
		var idle: float = (p.global_position - s0).length()
		action(dir, true)
		await phys(6)
		var p0: Vector2 = p.global_position
		var n := randi_range(20, 45)
		await phys(n)
		var p1: Vector2 = p.global_position
		action(dir, false)
		await phys(3)
		var p2: Vector2 = p.global_position
		await phys(10)
		out["move"][dir] = {"d": vec(p1 - p0), "t": seconds(n), "idle": idle, "after": (p.global_position - p2).length()}
	release_all()
	await coins()


func coins() -> void:
	var drop := randi_range(1, 3)
	var scene = await open_with(MAIN, func(inst: Node):
		var all := []
		for n in inst.find_children("*", "", true, false):
			if n.is_in_group("coins"):
				all.append(n)
		all.shuffle()
		for i in min(drop, all.size() - 2):
			all[i].get_parent().remove_child(all[i])
			all[i].free()
	)
	if scene == null:
		return
	var list := get_nodes_in_group("coins")
	list.shuffle()
	out["total"] = list.size()
	var sl = find("ScoreLabel")
	var wl = find("WinLabel")
	out["score0"] = sl.text if sl is Label else null
	out["win_exists"] = wl is Label
	out["win0"] = wl.is_visible_in_tree() if wl is CanvasItem else null
	var p = find("Player")
	if not alive(p):
		return
	var steps := []
	for i in list.size():
		var c = list[i]
		var at: Vector2 = c.global_position
		if i == 0:  # walk into the first coin
			p.global_position = at + Vector2(-70, 0)
			await phys(2)
			action("ui_right", true)
			await phys(30)
			action("ui_right", false)
			await phys(3)
		else:
			p.global_position = at
			await phys(4)
		await phys(2)
		sl = find("ScoreLabel")
		wl = find("WinLabel")
		steps.append({"removed": not alive(c), "label": sl.text if sl is Label else null,
			"win": wl.is_visible_in_tree() if wl is CanvasItem else null, "win_text": wl.text if wl is Label else null})
		p.global_position = Vector2(-500, -500)  # off the level, away from every coin
		await phys(3)
	await phys(10)
	sl = find("ScoreLabel")
	out["score_end"] = sl.text if sl is Label else null
	out["steps"] = steps
