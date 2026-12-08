---
max_turns: 60
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite]
plugins: ["../.."]
runs: 3
---

Add a cost column to the results table: cost per kilogram in dollars, 0.00 for sun, 0.00 for shade and 4.20 for solar, aligned on the decimal point like the other numbers. Update the caption to mention cost ("Final moisture, drying time and cost per method."). Make sure the document still builds.
