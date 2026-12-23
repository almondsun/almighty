---
needs: godot
lane: godot
timeout_seconds: 2400
max_turns: 90
---
This folder is a Godot 4 project whose game scene is `res://scenes/game.tscn`. It needs a main menu. Please add one:

1. Create the menu scene `res://scenes/menu.tscn` and make it the project's main scene, so the game opens on the menu.
2. The menu has three buttons, Button nodes named `Start`, `Options` and `Quit`, visible and clickable when the menu opens (window size 1152x648).
3. Clicking `Start` changes to the game scene `res://scenes/game.tscn`.
4. Clicking `Options` shows a panel, a Control named `OptionsPanel` that is hidden when the menu opens. It holds an HSlider named `Volume` with a range of 0 to 100 in steps of 1.
5. The volume is saved as soon as the slider's value changes, to `user://settings.cfg` (a ConfigFile, section `audio`, key `volume`). When the menu opens, the slider shows the saved volume, so it survives closing and restarting the game. With no saved volume the slider shows 100.
6. Clicking `Quit` closes the game.
