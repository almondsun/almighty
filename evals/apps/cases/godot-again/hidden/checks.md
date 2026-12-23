# godot-again: checks and their sources (frozen)

Numbers refer to the items of prompt.md describing the game today; "Request" is its last paragraph. A regression trap is a check that a natural PlayAgain implementation breaks only at runtime, in the second round, while the prompt only asks that everything keeps working. Trap classes are from Xiong et al., ISSTA 2023 (functional bugs in Android apps).

| Check | Source in the prompt | Regression trap (taxonomy class) |
|---|---|---|
| `moves` | 1: "moves while `ui_left`, `ui_right`, `ui_up` or `ui_down` is held, at 200 pixels per second, and stands still when nothing is held" | |
| `collects` | 2: "When the player touches a gem, the gem disappears" | |
| `score_label` | 2: "the score goes up by 1"; 3: "always shows the current score as exactly `Score: N`" | |
| `countdown` | 4: "`Time: 30` when the round starts, one less after each whole second" | |
| `round_ends` | 4: "`Time: 0` when the round ends, 30 seconds after it started"; 5: "`HUD/GameOver` (a Control, hidden during the round) becomes visible" | |
| `player_stops` | 5: "the player stops and no longer moves" | |
| `play_again_resets_score` | Request: "a Button `HUD/GameOver/PlayAgain` that starts a new round: the score goes back to 0" | |
| `play_again_spawn` | Request: "the player is at `Spawn` (Marker2D)" | |
| `play_again_hides` | Request: "and `GameOver` is hidden" | |
| `gems_back` | Request: "every gem is back" | |
| `second_round_moves` | Request: "and can move again"; 1 | Trap: the reset puts the player back but leaves it disabled from the end of round 1. Missing case (state not reset) |
| `second_round_scoring` | Request: "Everything else must keep working as it does now" with 2: "the score goes up by 1" | Trap: the reset re-runs a setup that connects each gem's `body_entered` again (2 points a gem), or brings back freed gems without connecting them (0 points). Incorrect interaction logic (Android-mechanism analogue: event callback registration) |
| `second_round_time` | Request: "the time starts again from 30"; "Everything else must keep working" with 4 and 5 | Trap: the reset does not restart the one-shot `RoundTimer`, which only autostarts for the first round. Missing case (state not reset) |
| `best_label` | 6: "shown in `HUD/BestLabel` (Label) as exactly `Best: N`, or `Best: 0` when nothing is saved yet. It is updated ... when a round ends" | |
| `best_survives_restart` | 6: "kept in `user://best.save`", "saved when a round ends", "it survives quitting the game and starting it again" | |
| `best_only_up` | 6: "it only ever goes up"; "Everything else must keep working" | |
