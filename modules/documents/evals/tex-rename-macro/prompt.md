---
max_turns: 60
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite]
plugins: ["../.."]
runs: 3
---

Rename the `\vect` macro to `\vb` everywhere, and make `\vb` print bold upright vectors with `\boldsymbol` instead of `\mathbf`. Make sure the document still builds.
