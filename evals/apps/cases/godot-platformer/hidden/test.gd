# The platformer judge's test: walking, jumping on the ground and in the air, gems and the score label, the fall
# reset and the restart button. Fills `out` with what it saw; hidden/grade.py decides.
extends "res://__judge__/base.gd"

const MAIN := "res://scenes/main.tscn"


func label() -> Variant:
	var l = find("ScoreLabel")
	return l.text if l is Label else null


func player() -> Node:
	var p = find("Player")
	return p if alive(p) else null


func tap(a: String) -> void:
	action(a, true)
	await phys(3)
	action(a, false)


func run() -> void:
	seed(int(args.get("seed", 1)))
	out["walk"] = {}
	for dir in ["ui_right", "ui_left"]:
		await open(MAIN)
		var p = player()
		if p == null:
			return
		await phys(10)
		action(dir, true)
		await phys(6)
		var p0: Vector2 = p.global_position
		var n := randi_range(20, 40)
		await phys(n)
		out["walk"][dir] = {"d": vec(p.global_position - p0), "t": seconds(n)}
		action(dir, false)
		await phys(2)

	# a jump from the ground
	await open(MAIN)
	var p = player()
	await phys(10)
	var y0: float = p.global_position.y
	var top := y0
	await tap("ui_accept")
	for i in 40:
		await physics_frame
		top = min(top, p.global_position.y)
	out["rise"] = y0 - top

	# the same jump twice, once with a second press in mid-air: the paths must not differ
	var wait := randi_range(14, 20)
	var ends := []
	for second in [true, false]:
		await open(MAIN)
		p = player()
		await phys(10)
		await tap("ui_accept")
		await phys(wait)
		out["air_height"] = p.global_position.y
		if second:
			await tap("ui_accept")
		else:
			await phys(3)
		await phys(10)
		ends.append(p.global_position.y)
	out["air_jump_y"] = ends
	out["ground_y"] = y0

	await gems()
	await fall()
	await restart()


func gems() -> void:
	await open(MAIN)
	var p = player()
	var list := get_nodes_in_group("gems")
	list.shuffle()
	out["gem_total"] = list.size()
	out["gem_labels"] = [label()]
	out["gem_removed"] = []
	for i in randi_range(2, list.size()):
		p.global_position = list[i].global_position
		p.velocity = Vector2.ZERO
		await phys(4)
		out["gem_removed"].append(not alive(list[i]))
		out["gem_labels"].append(label())


func fall() -> void:
	await open(MAIN)
	var p = player()
	var spawn = find("Spawn")
	var g = get_nodes_in_group("gems")[randi() % get_nodes_in_group("gems").size()]
	p.global_position = g.global_position
	await phys(4)
	out["fall_label0"] = label()
	p.global_position = Vector2(randf_range(-400, -150), 300)
	p.velocity = Vector2.ZERO
	var low := -INF
	for i in 180:
		await physics_frame
		p = player()
		if p == null:
			return
		low = max(low, p.global_position.y)
	out["fall_lowest"] = low
	out["fall_end"] = vec(p.global_position)
	out["fall_spawn"] = vec(spawn.global_position) if spawn is Node2D else null
	out["fall_label"] = label()


func restart() -> void:
	await open(MAIN)
	var p = player()
	var total := get_nodes_in_group("gems").size()
	var list := get_nodes_in_group("gems")
	list.shuffle()
	for i in randi_range(1, 3):
		p.global_position = list[i].global_position
		await phys(4)
	p.global_position = Vector2(randf_range(500, 1000), 300)
	await phys(3)
	out["restart_before"] = label()
	var b = find("RestartButton")
	if not (b is Button):
		return
	await click(b)
	await phys(20)
	p = player()
	var spawn = find("Spawn")
	out["restart_player"] = vec(p.global_position) if p else null
	out["restart_spawn"] = vec(spawn.global_position) if spawn is Node2D else null
	out["restart_label"] = label()
	out["restart_gems"] = [get_nodes_in_group("gems").size(), total]
