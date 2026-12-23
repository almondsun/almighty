extends Control

const SETTINGS := "user://settings.cfg"
const GAME := "res://scenes/game.tscn"

@onready var volume: HSlider = $OptionsPanel/Volume


func _ready() -> void:
	volume.min_value = 0
	volume.max_value = 100
	volume.step = 1
	var cfg := ConfigFile.new()
	var saved = 100
	if cfg.load(SETTINGS) == OK:
		saved = cfg.get_value("audio", "volume", 100)
	volume.set_value_no_signal(saved)
	volume.value_changed.connect(_on_volume_changed)
	$Buttons/Start.pressed.connect(func(): get_tree().change_scene_to_file(GAME))
	$Buttons/Options.pressed.connect(func(): $OptionsPanel.visible = not $OptionsPanel.visible)
	$Buttons/Quit.pressed.connect(func(): get_tree().quit())


func _on_volume_changed(value: float) -> void:
	var cfg := ConfigFile.new()
	cfg.load(SETTINGS)
	cfg.set_value("audio", "volume", int(value))
	cfg.save(SETTINGS)
