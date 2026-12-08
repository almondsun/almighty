---
max_turns: 60
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite]
plugins: ["../.."]
runs: 3
---

Badges need a colour: change `badge` in lib.typ to take the colour as a second, required argument and use it as the fill. Use green for vegan, yellow for vegetarian and blue for gluten free in every dish. Make sure the menu still compiles.
