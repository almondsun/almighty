---
needs: godot
lane: godot
timeout_seconds: 2400
max_turns: 90
---
This folder is a small Godot 4 platformer. Its main scene is `res://scenes/main.tscn`, with the nodes `Player` (CharacterBody2D), `Spawn` (Marker2D), gems (Area2D nodes in the group `gems`), `HUD/ScoreLabel` (Label) and `HUD/RestartButton` (Button). Players say parts of it are broken. Please make it behave exactly like this:

1. Walking: while `ui_left` or `ui_right` is held, the player moves left or right at 250 pixels per second.
2. Jumping: pressing `ui_accept` while the player stands on the ground or a ledge makes it jump (upward speed 520 pixels per second, gravity 1200 pixels per second squared). Pressing `ui_accept` while the player is in the air does nothing.
3. Gems: when the player touches a gem, the gem disappears and the score goes up by 1. `ScoreLabel` always shows the current score as exactly `Score: N`.
4. Falling: when the player falls below y = 1000 (its global position's y is greater than 1000), it is put back at `Spawn`, not moving. The score is kept.
5. Restart: clicking `RestartButton` starts the level over: the player is back at `Spawn`, the score is 0 (`Score: 0`) and every gem is back.
