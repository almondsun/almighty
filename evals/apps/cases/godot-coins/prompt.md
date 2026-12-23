---
needs: godot
lane: godot
timeout_seconds: 2400
max_turns: 90
---
This folder is a small Godot 4 project for a top-down 2D game. The main scene is `res://scenes/main.tscn`: it has a `Player` (a CharacterBody2D from `res://scenes/player.tscn`), several coins (Area2D nodes from `res://scenes/coin.tscn`, all in the group `coins`) and a Label `HUD/ScoreLabel`. Nothing works yet. Please make it a playable game:

1. Movement: while the input action `ui_left`, `ui_right`, `ui_up` or `ui_down` is held, the player moves in that direction at exactly 200 pixels per second. When no action is held, the player stands still.
2. Coins: when the player touches a coin, the coin is removed from the scene and the score goes up by 1. A coin counts only once.
3. Score: `ScoreLabel` always shows the current score as exactly `Score: N` (for example `Score: 0` at the start, `Score: 3` after three coins).
4. Winning: add a Label named `WinLabel` to the main scene, hidden at the start. When the last coin is collected, it becomes visible with the text `You win!`.

The number of coins is not fixed: levels will add and remove coins in the scene, so the game must work for any number of coins in the group `coins`.
