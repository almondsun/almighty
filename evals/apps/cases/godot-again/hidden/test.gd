# The godot-again judge's test, one phase per Godot run (args.phase):
# "rounds": movement, then a full round (collecting, the countdown, the end), PlayAgain and a full second round
# (moving, collecting, the countdown, the end);
# "best1", "best2", "best3": three launches on the same user://, one round each in the first two (args.a gems,
# then args.b fewer gems), reading BestLabel at each start and round end.
# Fills `out` with what it saw; hidden/grade.py decides.
extends "res://__judge__/base.gd"

const MAIN := "res://scenes/main.tscn"
const PARK := Vector2(-500, -500)  # off the level, away from every gem
const CAP := 33.0  # seconds to wait for a round to end


func text(n: String) -> Variant:
	var l = find(n)
	return l.text if l is Label else null


func shown(n: String) -> bool:
	var c = find(n)
	return c is CanvasItem and c.is_visible_in_tree()


func gone(g) -> bool:
	return not alive(g) or not g.is_visible_in_tree()


func gems() -> Array:
	"""The gems a player can see: alive, visible members of the group `gems`."""
	var list := []
	for g in get_nodes_in_group("gems"):
		if alive(g) and g.is_visible_in_tree():
			list.append(g)
	return list


func spots(list: Array) -> Array:
	var s := []
	for g in list:
		s.append(vec(g.global_position))
	return s


func player() -> Node:
	var p = find("Player")
	return p if alive(p) and p is Node2D else null


func since(f0: int) -> float:
	return float(Engine.get_physics_frames() - f0) / Engine.physics_ticks_per_second


func wait_until(f0: int, t: float) -> void:
	while since(f0) < t:
		await physics_frame


func collect(n: int) -> Array:
	"""Touches n random visible gems one by one; for each, whether it went and what ScoreLabel read."""
	var list := gems()
	list.shuffle()
	var steps := []
	for i in min(n, list.size()):
		var p = player()
		if p == null:
			break
		p.global_position = list[i].global_position
		p.velocity = Vector2.ZERO
		await phys(4)
		steps.append({"gone": gone(list[i]), "label": text("ScoreLabel")})
	var p = player()
	if p:
		p.global_position = PARK
	await phys(2)
	return steps


func wait_end(f0: int) -> Variant:
	"""Seconds from f0 until GameOver shows, or null when it does not within CAP."""
	while since(f0) < CAP:
		await physics_frame
		if shown("GameOver"):
			return since(f0)
	return null


func run() -> void:
	seed(int(args.get("seed", 1)))
	out["user_dir"] = OS.get_user_data_dir()
	var phase: String = args.get("phase", "")
	if phase == "rounds":
		await moves()
		await rounds()
	elif phase in ["best1", "best2", "best3"]:
		await best(phase)


func moves() -> void:
	out["move"] = {}
	for dir in ["ui_right", "ui_left", "ui_up", "ui_down"]:
		await open(MAIN)
		var p = player()
		if p == null:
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


func rounds() -> void:
	if await open(MAIN) == null:
		return
	var f0 := Engine.get_physics_frames()
	var p = player()
	if p == null:
		return
	# round 1
	var all := gems()
	out["total"] = all.size()
	out["r1_gems"] = spots(all)
	out["r1_score0"] = text("ScoreLabel")
	out["r1_time0"] = text("TimeLabel")
	out["r1_over0"] = shown("GameOver")
	out["r1_steps"] = await collect(randi_range(2, all.size()))
	var n1 := randi_range(3, 8)
	await wait_until(f0, n1 + 0.5)
	out["r1_time_n"] = [n1, text("TimeLabel")]
	out["r1_end"] = await wait_end(f0)
	await phys(2)
	out["r1_time_end"] = text("TimeLabel")
	out["r1_score_end"] = text("ScoreLabel")
	out["r1_over_end"] = shown("GameOver")
	p = player()
	if p:
		var at: Vector2 = p.global_position
		action("ui_right", true)
		await phys(30)
		action("ui_right", false)
		out["stopped_moved"] = (p.global_position - at).length() if alive(p) else null
	# Play again
	var b = find("PlayAgain")
	if not (b is Button and b.is_visible_in_tree()):
		return
	p = player()
	if p:
		p.global_position = Vector2(randf_range(250, 350), randf_range(260, 400))
	await phys(2)
	await click(b)
	f0 = Engine.get_physics_frames()
	await phys(2)
	p = player()
	var spawn = find("Spawn")
	out["r2_player"] = vec(p.global_position) if p else null
	out["r2_spawn"] = vec(spawn.global_position) if spawn is Node2D else null
	out["r2_score0"] = text("ScoreLabel")
	out["r2_time0"] = text("TimeLabel")
	out["r2_over0"] = shown("GameOver")
	out["r2_gems"] = spots(gems())
	# round 2
	p = player()
	if p:
		var dir: String = ["ui_right", "ui_left"][randi() % 2]
		action(dir, true)
		await phys(6)
		var q0: Vector2 = p.global_position
		var n := randi_range(20, 40)
		await phys(n)
		out["r2_move"] = {"dir": dir, "d": vec(p.global_position - q0), "t": seconds(n)}
		action(dir, false)
		await phys(3)
	out["r2_steps"] = await collect(randi_range(1, gems().size()))
	var n2 := randi_range(3, 8)
	await wait_until(f0, n2 + 0.5)
	out["r2_time_n"] = [n2, text("TimeLabel")]
	out["r2_end"] = await wait_end(f0)


func best(phase: String) -> void:
	if await open(MAIN) == null:
		return
	var f0 := Engine.get_physics_frames()
	out["best_start"] = text("BestLabel")
	if phase == "best3":
		return
	out["steps"] = await collect(int(args.get("a" if phase == "best1" else "b", 0)))
	out["end"] = await wait_end(f0)
	await phys(2)
	out["score_end"] = text("ScoreLabel")
	out["best_end"] = text("BestLabel")
	out["saved"] = FileAccess.file_exists("user://best.save")
