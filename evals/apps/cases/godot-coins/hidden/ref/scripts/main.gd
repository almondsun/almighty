extends Node2D

var score := 0
var left := 0

@onready var score_label: Label = $HUD/ScoreLabel
@onready var win_label: Label = $HUD/WinLabel


func _ready() -> void:
	win_label.hide()
	for coin in get_tree().get_nodes_in_group("coins"):
		left += 1
		coin.collected.connect(_on_coin_collected)
	_show()


func _on_coin_collected() -> void:
	score += 1
	left -= 1
	_show()
	if left == 0:
		win_label.text = "You win!"
		win_label.show()


func _show() -> void:
	score_label.text = "Score: %d" % score
