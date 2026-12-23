---
needs: godot
lane: godot
timeout_seconds: 2400
max_turns: 90
---
This folder is my little Godot 4 gem-collecting game. Right now it plays a single round:

1. The main scene is `res://scenes/main.tscn`. The `Player` (CharacterBody2D) moves while `ui_left`, `ui_right`, `ui_up` or `ui_down` is held, at 200 pixels per second, and stands still when nothing is held.
2. Gems are Area2D nodes in the group `gems`, placed in the scene. When the player touches a gem, the gem disappears and the score goes up by 1.
3. `HUD/ScoreLabel` (Label) always shows the current score as exactly `Score: N`.
4. `HUD/TimeLabel` (Label) shows the time left in whole seconds as exactly `Time: N`: `Time: 30` when the round starts, one less after each whole second (`Time: 29` after 1 second, `Time: 28` after 2 seconds), and `Time: 0` when the round ends, 30 seconds after it started.
5. When the time runs out, the round ends: the player stops and no longer moves, and `HUD/GameOver` (a Control, hidden during the round) becomes visible.
6. The best score is kept in `user://best.save` and shown in `HUD/BestLabel` (Label) as exactly `Best: N`, or `Best: 0` when nothing is saved yet. It is updated and saved when a round ends, it only ever goes up, and it survives quitting the game and starting it again.

Please add a Button `HUD/GameOver/PlayAgain` that starts a new round: the score goes back to 0, the time starts again from 30, every gem is back, the player is at `Spawn` (Marker2D) and can move again, and `GameOver` is hidden. Everything else must keep working as it does now.
