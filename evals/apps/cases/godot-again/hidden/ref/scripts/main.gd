extends Node2D

const SAVE_PATH := "user://best.save"

var score := 0
var best := 0

@onready var player: CharacterBody2D = $Player
@onready var spawn: Marker2D = $Spawn
@onready var round_timer: Timer = $RoundTimer
@onready var score_label: Label = $HUD/ScoreLabel
@onready var time_label: Label = $HUD/TimeLabel
@onready var best_label: Label = $HUD/BestLabel
@onready var game_over: Control = $HUD/GameOver


func _ready() -> void:
	best = _load_best()
	for gem in get_tree().get_nodes_in_group("gems"):
		gem.body_entered.connect(_on_gem_body_entered.bind(gem))
	round_timer.timeout.connect(end_round)
	$HUD/GameOver/PlayAgain.pressed.connect(start_round)
	start_round()


func _process(_delta: float) -> void:
	time_label.text = "Time: %d" % ceili(round_timer.time_left)


func start_round() -> void:
	score = 0
	for gem in get_tree().get_nodes_in_group("gems"):
		gem.show()
		gem.set_deferred("monitoring", true)
	player.global_position = spawn.global_position
	player.velocity = Vector2.ZERO
	player.set_physics_process(true)
	game_over.hide()
	round_timer.start()
	_update_hud()


func end_round() -> void:
	player.velocity = Vector2.ZERO
	player.set_physics_process(false)
	game_over.show()
	best = maxi(best, score)
	_save_best(best)
	_update_hud()


func _on_gem_body_entered(body: Node2D, gem: Area2D) -> void:
	if body != player:
		return
	gem.hide()
	gem.set_deferred("monitoring", false)
	score += 1
	_update_hud()


func _update_hud() -> void:
	score_label.text = "Score: %d" % score
	best_label.text = "Best: %d" % best


func _load_best() -> int:
	if not FileAccess.file_exists(SAVE_PATH):
		return 0
	var file := FileAccess.open(SAVE_PATH, FileAccess.READ)
	return file.get_32()


func _save_best(value: int) -> void:
	var file := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	file.store_32(value)
