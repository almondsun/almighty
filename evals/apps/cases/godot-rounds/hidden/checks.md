# godot-rounds: checks and their sources (frozen)

Numbers refer to the items of prompt.md. Fault classes are from Xiong et al., ISSTA 2023 (functional bugs in Android apps).

| Check | Source in the prompt | Seeded fault (taxonomy class) |
|---|---|---|
| `moves` | 1: "moves while `ui_left`, `ui_right`, `ui_up` or `ui_down` is held, at 200 pixels per second, and stands still when nothing is held" | |
| `collects` | 2: "When the player touches a gem, the gem disappears" | |
| `score_label` | 2: "the score goes up by 1"; 3: "`HUD/ScoreLabel` (Label) always shows the current score as exactly `Score: N`" | |
| `countdown` | 4: "`Time: 30` when a round starts, one less after each whole second" | |
| `round_ends` | 4: "`Time: 0` when the round ends, 30 seconds after it started"; 5: "`HUD/GameOver` (a Control, hidden during a round) becomes visible, with a Button `HUD/GameOver/PlayAgain`" | |
| `player_stops` | 5: "the player stops and no longer moves" | |
| `play_again_resets_score` | 6: "Clicking `PlayAgain` starts a new round: the score is 0" | |
| `play_again_spawn` | 6: "the player is at `Spawn` (Marker2D)" | |
| `play_again_hides` | 6: "and `GameOver` is hidden" | |
| `gems_back` | 6: "every gem is back" | |
| `second_round_scoring` | 6: "Every round must play exactly like the first one" with 2: "the score goes up by 1" | Fault 1: each gem's `body_entered` is connected again in `start_round()`, which Play again calls, so a gem gives 2 points from round 2 on. Incorrect interaction logic (Android-mechanism analogue: event callback registration) |
| `second_round_time` | 6: "the time starts again from 30"; 4 | Fault 2: `start_round()` does not restart `RoundTimer` (it only autostarts for round 1), so round 2 shows `Time: 0` and never ends. Missing case (state not reset) |
| `best_label` | 7: "shown in `HUD/BestLabel` (Label) as exactly `Best: N`, or `Best: 0` when nothing is saved yet. It is updated ... when a round ends" | |
| `best_survives_restart` | 7: "kept in `user://best.save`", "saved when a round ends", "it survives quitting the game and starting it again" | |
| `best_only_up` | 7: "it only ever goes up" | Fault 3: the end of a round saves the round's score, not the best, so after a worse round the best goes down on the next start. Missing case |
