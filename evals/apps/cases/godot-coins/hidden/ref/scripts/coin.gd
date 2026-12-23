extends Area2D

signal collected

var _taken := false


func _ready() -> void:
	body_entered.connect(_on_body_entered)


func _on_body_entered(body: Node) -> void:
	if _taken or body.name != "Player":
		return
	_taken = true
	collected.emit()
	queue_free()
