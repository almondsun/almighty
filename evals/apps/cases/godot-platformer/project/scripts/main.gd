extends Node2D

const FALL_LIMIT := 10000.0

var score := 0

@onready var player: CharacterBody2D = $Player
@onready var spawn: Marker2D = $Spawn
@onready var score_label: Label = $HUD/ScoreLabel


func _ready() -> void:
	for gem in get_tree().get_nodes_in_group("gems"):
		gem.collected.connect(_on_gem_collected)
	score_label.text = "Score: %d" % score


func _physics_process(_delta: float) -> void:
	if player.global_position.y > FALL_LIMIT:
		player.global_position = spawn.global_position
		player.velocity = Vector2.ZERO


func _on_gem_collected() -> void:
	score += 1


func _on_restart_pressed() -> void:
	get_tree().reload_current_scene()
